"""
Pipeline de analisis nutricional BioBalance.
Fase 1: Reconocimiento Visual (Gemini Flash API - 100% DYNAMICO)
Fase 2: Verificacion Nutricional (Edamam Food Database)
Fase 3: Sugerencias Clinicas
"""
import json
import base64
import re
from typing import Dict

from app.core.config import settings
from app.services.edamam_fooddata import search_food_nutrition
import google.generativeai as genai

# Setup legacy SDK (sometimes bypasses 404 depending on region config)
genai.configure(api_key=settings.GEMINI_API_KEY)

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

def _clean_json(raw_text: str) -> dict:
    raw_text = raw_text.strip()
    raw_text = re.sub(r"```json\s*", "", raw_text)
    raw_text = re.sub(r"```\s*", "", raw_text)
    raw_text = raw_text.strip()
    try:
        return json.loads(raw_text)
    except json.JSONDecodeError:
        match = re.search(r'\{.*\}', raw_text, re.DOTALL)
        if match:
            try:
                return json.loads(match.group())
            except:
                pass
        return {}

def analyze_food_image_gemini(base64_image: str, user_profile=None) -> dict:
    try:
        goal = getattr(user_profile, "physical_goal", "MAINTENANCE") if user_profile else "MAINTENANCE"
        diet = DIET_PLANS.get(goal, DIET_PLANS["MAINTENANCE"])
        goal_label = GOAL_LABELS.get(goal, goal)

        # FASE 1: RECONOCIMIENTO VISUAL (Gemini Real y Dinámico)
        print("[BioBalance] == FASE 1: Reconocimiento Visual (API REAL) ==")
        
        image_data = base64_image
        if "," in base64_image:
            image_data = base64_image.split(",")[1]
        image_bytes = base64.b64decode(image_data)

        prompt_vision = """Eres un experto analista de alimentos.
Examina la comida en la imagen y devuelve UNICAMENTE un JSON valido resumiendo lo que ves. No uses markdown. Ejemplo:
{
  "food": "Nombre del plato exacto",
  "ingredients": [
    {"name_en": "nombre especifico en ingles", "name_es": "nombre en espanol", "grams": 150}
  ]
}"""
        
        try:
            model = genai.GenerativeModel('gemini-1.5-flash')
            image_parts = [
                {"mime_type": "image/jpeg", "data": image_bytes}
            ]
            resp_vision = model.generate_content([image_parts[0], prompt_vision])
            vision_data = _clean_json(resp_vision.text)
        except Exception as e:
            raise Exception(f"Límite o Clave Rechazada por Google: {e}")
        
        food_name = vision_data.get("food", "Plato identificado")
        ingredients_list = vision_data.get("ingredients", [])
        
        if not ingredients_list:
            ingredients_list = [{"name_en": food_name, "name_es": food_name, "grams": 300}]

        # FASE 2: VERIFICACION NUTRICIONAL (Edamam REST API)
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
            "cuisine_type": "Detectado Dinámicamente por IA",
            "macros": verified_macros,
            "ingredients": final_ingredients,
            "portion": f"~{int(total_grams)}g aprox",
            "daily_calories_pct": daily_pct,
            "calories_remaining": cal_remain,
            "calorie_verdict": verdict,
            "calorie_verdict_detail": verdict_detail,
            "diet_compatibility": compat,
            "diet_compatibility_reason": f"Evaluado en tiempo real contra plan {goal_label}",
            "impact_on_goal": "Actualizado dinámicamente",
            "medical_alerts": [],
            "substitutions": [],
            "recommendations": [verdict_detail]
        }

    except Exception as e:
        error_str = str(e)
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
            "diet_compatibility_reason": "No se pudo consultar tu dieta real.",
            "impact_on_goal": f"ALERTA TÉCNICA: {error_str}",
            "medical_alerts": ["Tu API Key no tiene saldo o tu país no lo permite."],
            "substitutions": [],
            "recommendations": ["Genera una Key con facturación o usa el sistema mockeado."]
        }
