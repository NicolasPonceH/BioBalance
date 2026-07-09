import random

def analyze_food_image(base64_image: str, user_profile):
    mock_foods = [
        {"name": "Porción de Pizza", "calories": 450, "carbs": 50, "protein": 15, "fat": 20},
        {"name": "Ensalada César", "calories": 350, "carbs": 15, "protein": 20, "fat": 25},
        {"name": "Hamburguesa Doble", "calories": 1100, "carbs": 120, "protein": 40, "fat": 50},
        {"name": "Salmón con Vegetales", "calories": 400, "carbs": 10, "protein": 35, "fat": 20}
    ]
    # Usar longitud del string o un factor pseudo-aleatorio para devolver algo distinto (mock realista)
    factor = len(base64_image) % len(mock_foods) if base64_image else random.randint(0, 3)
    detected = mock_foods[factor]
    
    alerts = []
    conds = user_profile.medical_conditions if user_profile.medical_conditions else []
    conds_str = str(conds).lower()
    
    if ("diabetes" in conds_str or "insulina" in conds_str) and detected["carbs"] > 30:
        alerts.append("⚠️ ¡Alerta Biológica! Alto contenido de carbohidratos detectado. Este plato puede causar un pico de glucosa. Sugerimos ensalada como guarnición.")
    
    if user_profile.physical_goal == "WEIGHT_LOSS" and detected["calories"] > 500:
        alerts.append("⚠️ Exceso calórico. Recomendamos consumir solo media porción para mantenerte en déficit.")
        
    if user_profile.physical_goal == "MUSCLE_GAIN" and detected["protein"] < 20:
        alerts.append("💡 Sugerencia: Agrega una porción extra de proteína magra para nutrir el músculo.")

    if not alerts:
        alerts.append("✅ Excelente elección nutricional, balanceada para tu perfil.")

    return {
        "food": detected["name"],
        "macros": detected,
        "recommendations": alerts
    }
