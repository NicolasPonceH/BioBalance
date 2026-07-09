"""
Pipeline de analisis nutricional BioBalance.
Fase 1: Reconocimiento Visual (HuggingFace Transformers Local)
Fase 2: Verificacion Nutricional (Edamam Food Database)
Fase 3: Sugerencias Clinicas
"""
import io
import json
import base64
import time
from typing import Dict

from PIL import Image
import torch
from transformers import pipeline

# Evitar deadlocks de CPU/OpenMP en servidores FastAPI multihilo
torch.set_num_threads(2)

from app.core.config import settings
from app.services.edamam_fooddata import search_food_nutrition

# Precargar el modelo en memoria globalmente evita descargar o 
# instanciar pesos en cada request, mejorando la latencia a costa de RAM.
# Variables globales para cachear el modelo dinámicamente y no bloquear el arranque
image_classifier = None

# --- Datos de dieta por objetivo ---
GOAL_LABELS = {
    "WEIGHT_LOSS": "perdida de peso",
    "MUSCLE_GAIN": "ganancia muscular",
    "MAINTENANCE": "mantenimiento",
}

DIET_PLANS = {
    "WEIGHT_LOSS":  {"daily_calories": 1600, "protein_g": 130, "carbs_g": 170, "fat_g": 47},
    "MUSCLE_GAIN":  {"daily_calories": 2800, "protein_g": 180, "carbs_g": 320, "fat_g": 65},
    "MAINTENANCE":  {"daily_calories": 2000, "protein_g": 100, "carbs_g": 250, "fat_g": 67},
}

def analyze_food_image_local(base64_image: str, user_profile=None) -> dict:
    try:
        goal = getattr(user_profile, "physical_goal", "MAINTENANCE") if user_profile else "MAINTENANCE"
        diet = DIET_PLANS.get(goal, DIET_PLANS["MAINTENANCE"])
        goal_label = GOAL_LABELS.get(goal, goal)

        # FASE 1: RECONOCIMIENTO VISUAL (Local)
        global image_classifier
        if image_classifier is None:
            print("[HuggingFace] Cargando modelo preentrenado Food-101 localmente por primera vez... (Podría demorar)")
            image_classifier = pipeline("image-classification", model="nateraw/food")
            print("[HuggingFace] Modelo cargado en RAM satisfactoriamente.")

        print("[BioBalance] == FASE 1: Reconocimiento Visual (ML Local) ==")
        
        image_data = base64_image
        if "," in base64_image:
            image_data = base64_image.split(",")[1]
        image_bytes = base64.b64decode(image_data)
        
        # Convertir bytes a imagen PIL y optimizar para ML (evita cuelgues por fotos HD)
        image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        image.thumbnail((512, 512))
        
        # Inferencia Local
        start_time = time.time()
        results = image_classifier(image)
        latency = time.time() - start_time
        
        # results es una lista de diccionarios, tomaremos la cat ganadora
        if not results:
            raise Exception("El modelo no pudo clasificar la imagen.")
            
        best_match = results[0]
        label_raw = best_match['label'] # ej: "hamburger", "pizza", "sushi"
        confidence = float(best_match['score'])
        
        food_name = label_raw.replace("_", " ").capitalize()
        print(f"[BioBalance AI] Plato detectado (Local): {food_name} con {(confidence*100):.1f}% de certidumbre en {latency:.2f}s")

        # FASE 2: VERIFICACION NUTRICIONAL (Edamam REST API)
        print("[BioBalance] == FASE 2: Verificacion con Edamam ==")

        ingredients_list = [{"name_en": food_name, "name_es": food_name, "grams": 300}]
        
        verified_macros = {"calories": 0.0, "protein": 0.0, "carbs": 0.0, "fat": 0.0, "fiber": 0.0}
        final_ingredients = []
        total_grams = 0

        for ing in ingredients_list:
            name_en = ing.get("name_en", "food")
            name_es = ing.get("name_es", name_en)
            grams   = float(ing.get("grams", 100))
            total_grams += grams

            edamam_result = search_food_nutrition(name_en)
            m_100 = edamam_result["macros_per_100g"]
            factor = grams / 100.0

            for k in verified_macros:
                verified_macros[k] += (m_100.get(k, 0) * factor)

            final_ingredients.append(f"{name_es.capitalize()} (~{int(grams)}g)")
            print(f"  -> {name_es}: {int(m_100['calories'] * factor)} kcal ({int(grams)}g)")

        for k in verified_macros:
            verified_macros[k] = int(round(verified_macros[k]))

        # VEREDICTO
        meal_cal    = verified_macros["calories"]
        daily_limit = diet["daily_calories"]
        cal_remain  = daily_limit - meal_cal
        daily_pct   = round((meal_cal / daily_limit) * 100) if daily_limit else 0

        if cal_remain <= 0:
            verdict = "EXCEDE_EL_LIMITE"
            verdict_detail = f"Este plato aporta {meal_cal} kcal, un {daily_pct}% de tu limite. Excedes en {abs(cal_remain)} kcal."
        else:
            verdict = "DENTRO_DEL_LIMITE"
            verdict_detail = f"Este plato aporta {meal_cal} kcal ({daily_pct}% del limite diario). Quedan {cal_remain} kcal disponibles."

        compat = "ALTO"
        if verified_macros["calories"] > 800:
            compat = "MEDIO"
        if cal_remain <= 0:
            compat = "BAJO"

        return {
            "food": food_name,
            "cuisine_type": "Detectado Localmente (Food-101 Open Source)",
            "macros": verified_macros,
            "ingredients": final_ingredients,
            "portion": f"~{int(total_grams)}g aprox",
            "daily_calories_pct": daily_pct,
            "calories_remaining": cal_remain,
            "calorie_verdict": verdict,
            "calorie_verdict_detail": verdict_detail,
            "diet_compatibility": compat,
            "diet_compatibility_reason": f"Evaluado en tiempo real contra plan {goal_label}",
            "impact_on_goal": f"Aporte detectado localmente ({confidence*100:.0f}% certeza)",
            "medical_alerts": [],
            "substitutions": [],
            "recommendations": [verdict_detail]
        }

    except Exception as e:
        error_str = str(e)
        import os
        with open("last_local_error.txt", "w", encoding="utf-8") as f:
            f.write(error_str)
        print(f"[BioBalance] ERROR LOCAL ML: {error_str}")
        return {
            "food": "Error de servicio vision",
            "cuisine_type": "",
            "macros": {"calories": 0, "protein": 0, "carbs": 0, "fat": 0},
            "ingredients": [],
            "portion": "",
            "daily_calories_pct": 0,
            "calories_remaining": 0,
            "calorie_verdict": "DESCONOCIDO",
            "calorie_verdict_detail": "Consulta fallida.",
            "diet_compatibility": "MEDIO",
            "diet_compatibility_reason": "Falló el modelo PyTorch local.",
            "impact_on_goal": f"ERROR ML LOCAL: {error_str}",
            "medical_alerts": [],
            "substitutions": [],
            "recommendations": ["Revisa el terminal para ver el error de RAM/PyTorch."]
        }
