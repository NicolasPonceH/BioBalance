"""
Servicio de reconocimiento visual de alimentos con Clarifai REST API.
Usa el modelo food-item-recognition via HTTP directo.
"""
import base64
import requests
from typing import Dict

from app.core.config import settings

CLARIFAI_API_URL = "https://api.clarifai.com/v2/models/food-item-recognition/outputs"


def recognize_food(base64_image: str) -> Dict:
    """
    Envia una imagen a Clarifai food-item-recognition via REST API.
    Acepta API Key o PAT.
    """
    pat = settings.CLARIFAI_PAT
    if not pat:
        print("[Clarifai] Falta CLARIFAI_PAT en .env")
        return {"foods": [], "error": "CLARIFAI_PAT no configurada"}

    try:
        # Limpiar prefijo data URL
        image_data = base64_image
        if "," in base64_image:
            image_data = base64_image.split(",")[1]

        headers = {
            "Authorization": f"Key {pat}",
            "Content-Type": "application/json",
        }

        payload = {
            "inputs": [
                {
                    "data": {
                        "image": {
                            "base64": image_data
                        }
                    }
                }
            ]
        }

        print("[Clarifai] Enviando imagen al modelo food-item-recognition...")
        resp = requests.post(CLARIFAI_API_URL, json=payload, headers=headers, timeout=15)

        if resp.status_code != 200:
            error_text = resp.text[:300]
            print(f"[Clarifai] HTTP {resp.status_code}: {error_text}")
            return {"foods": [], "error": f"HTTP {resp.status_code}: {error_text}"}

        data = resp.json()

        # Verificar status
        status = data.get("status", {})
        if status.get("code") != 10000:
            desc = status.get("description", "Error desconocido")
            print(f"[Clarifai] Status error: {desc}")
            return {"foods": [], "error": desc}

        foods = []
        outputs = data.get("outputs", [])
        if outputs:
            concepts = outputs[0].get("data", {}).get("concepts", [])
            for concept in concepts:
                value = concept.get("value", 0)
                if value >= 0.05:  # Umbral minimo 5%
                    foods.append({
                        "name": concept.get("name", "unknown"),
                        "confidence": round(value * 100, 1),
                    })

        foods.sort(key=lambda x: x["confidence"], reverse=True)

        top_foods = [f"{f['name']} ({f['confidence']}%)" for f in foods[:5]]
        print(f"[Clarifai] Detectados: {', '.join(top_foods) if top_foods else 'ninguno'}")

        return {"foods": foods, "error": None}

    except requests.exceptions.Timeout:
        print("[Clarifai] Timeout")
        return {"foods": [], "error": "Timeout conectando con Clarifai"}
    except Exception as e:
        print(f"[Clarifai] Error: {e}")
        return {"foods": [], "error": str(e)}
