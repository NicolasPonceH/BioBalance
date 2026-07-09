"""
Servicio de consulta nutricional con Edamam Food Database API v2.
Endpoint: https://api.edamam.com/api/food-database/v2/parser
900K+ alimentos con macros verificados y soporte NLP.
"""
import requests
from typing import Dict, Optional
from app.core.config import settings

EDAMAM_PARSER_URL = "https://api.edamam.com/api/food-database/v2/parser"


def search_food_nutrition(query: str) -> Optional[Dict]:
    """
    Busca un alimento en Edamam y devuelve macros por 100g.
    Edamam soporta NLP: puedes mandar "arroz blanco" o "fried fish 200g".
    """
    if not settings.EDAMAM_APP_ID or not settings.EDAMAM_APP_KEY:
        print("[Edamam] Faltan credenciales EDAMAM_APP_ID / EDAMAM_APP_KEY")
        return _fallback(query)

    try:
        params = {
            "app_id": settings.EDAMAM_APP_ID,
            "app_key": settings.EDAMAM_APP_KEY,
            "ingr": query,
            "nutrition-type": "cooking",
        }

        resp = requests.get(EDAMAM_PARSER_URL, params=params, timeout=8)

        if resp.status_code != 200:
            print(f"[Edamam] HTTP {resp.status_code}: {resp.text[:200]}")
            return _fallback(query)

        data = resp.json()
        hints = data.get("hints", [])
        parsed = data.get("parsed", [])

        # Intentar primero con parsed (resultado NLP exacto)
        if parsed:
            food_obj = parsed[0].get("food", {})
        elif hints:
            food_obj = hints[0].get("food", {})
        else:
            print(f"[Edamam] Sin resultados para: {query}")
            return _fallback(query)

        nutrients = food_obj.get("nutrients", {})

        macros = {
            "calories": nutrients.get("ENERC_KCAL", 0),
            "protein":  nutrients.get("PROCNT", 0),
            "carbs":    nutrients.get("CHOCDF", 0),
            "fat":      nutrients.get("FAT", 0),
            "fiber":    nutrients.get("FIBTG", 0),
        }

        result = {
            "name":           food_obj.get("label", query),
            "category":       food_obj.get("category", ""),
            "image":          food_obj.get("image", ""),
            "macros_per_100g": macros,
            "source":         "edamam",
        }

        print(f"[Edamam] OK {result['name']}: {macros['calories']} kcal/100g")
        return result

    except requests.exceptions.Timeout:
        print(f"[Edamam] Timeout al buscar: {query}")
        return _fallback(query)
    except Exception as e:
        print(f"[Edamam] Error: {e}")
        return _fallback(query)


def _fallback(query: str) -> Dict:
    """Fallback con valores genéricos si Edamam no responde."""
    return {
        "name": query,
        "category": "genérico",
        "image": "",
        "macros_per_100g": {
            "calories": 150,
            "protein": 5,
            "carbs": 20,
            "fat": 5,
            "fiber": 2,
        },
        "source": "fallback",
    }
