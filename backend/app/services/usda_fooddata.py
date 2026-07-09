import requests
from typing import Dict, List, Optional
from app.core.config import settings

FDC_SEARCH_URL = "https://api.nal.usda.gov/fdc/v1/foods/search"

# Algunos nombres de nutrientes que vienen en la API de la USDA
NUTRIENT_MAPPING = {
    "Energy": "calories",
    "Protein": "protein",
    "Carbohydrate, by difference": "carbs",
    "Total lipid (fat)": "fat",
    "Fiber, total dietary": "fiber",
    "Sodium, Na": "sodium_mg"
}

def search_food_macros(query: str) -> Optional[Dict]:
    """
    Busca un alimento en USDA FoodData Central y devuelve los macros por 100g.
    """
    if not settings.USDA_API_KEY:
        print("[USDA FoodData] Falta la API Key en el entorno.")
        return fallback_macros(query)

    try:
        params = {
            "api_key": settings.USDA_API_KEY,
            "query": query,
            "pageSize": 1,        # Solo nos interesa el primer resultado más relevante
            "dataType": "Foundation,SR Legacy" # Datos más confiables/académicos primero
        }
        resp = requests.get(FDC_SEARCH_URL, params=params, timeout=5)
        
        if resp.status_code != 200:
            print(f"[USDA FoodData] Error {resp.status_code}")
            return fallback_macros(query)
            
        data = resp.json()
        if not data.get("foods"):
            # Si no hay match con Foundation, intentamos Branded
            params["dataType"] = "Branded"
            resp = requests.get(FDC_SEARCH_URL, params=params, timeout=5)
            data = resp.json()
            if not data.get("foods"):
                print(f"[USDA FoodData] No se encontró: {query}")
                return fallback_macros(query)

        food = data["foods"][0]
        
        macros = {
            "calories": 0.0,
            "protein": 0.0,
            "carbs": 0.0,
            "fat": 0.0,
            "fiber": 0.0,
            "sodium_mg": 0.0
        }
        
        for nut in food.get("foodNutrients", []):
            name = nut.get("nutrientName")
            if name in NUTRIENT_MAPPING:
                key = NUTRIENT_MAPPING[name]
                # Si la unidad es kcal o gramos/mg
                macros[key] = nut.get("value", 0.0)

        return {
            "name": food.get("description", query),
            "macros_per_100g": macros
        }

    except Exception as e:
        print(f"[USDA FoodData] Error de conexión: {e}")
        return fallback_macros(query)

def fallback_macros(query: str):
    return {
        "name": query,
        "macros_per_100g": {
            "calories": 150, "protein": 5, "carbs": 10, "fat": 5, "fiber": 0, "sodium_mg": 0
        }
    }
