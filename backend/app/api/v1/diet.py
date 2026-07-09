from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.api.deps import get_current_user
from app.models.user import User

router = APIRouter()

MEAL_PLANS = {
    "WEIGHT_LOSS": [
        {"time": "07:00", "meal": "Desayuno", "foods": ["Avena con berries", "Claras de huevo", "Té verde"], "calories": 320, "protein": 25, "carbs": 40, "fat": 6, "emoji": "🌅"},
        {"time": "10:00", "meal": "Snack AM", "foods": ["Manzana", "Almendras (15g)"], "calories": 180, "protein": 4, "carbs": 22, "fat": 8, "emoji": "🍎"},
        {"time": "13:00", "meal": "Almuerzo", "foods": ["Pechuga de pollo", "Arroz integral", "Ensalada verde"], "calories": 480, "protein": 40, "carbs": 45, "fat": 10, "emoji": "🍽️"},
        {"time": "16:00", "meal": "Snack PM", "foods": ["Yogurt griego", "Nueces"], "calories": 200, "protein": 15, "carbs": 12, "fat": 9, "emoji": "🥜"},
        {"time": "19:00", "meal": "Cena", "foods": ["Salmón al horno", "Brócoli", "Quinoa"], "calories": 420, "protein": 38, "carbs": 30, "fat": 14, "emoji": "🐟"},
    ],
    "MUSCLE_GAIN": [
        {"time": "07:00", "meal": "Desayuno", "foods": ["Huevos revueltos (4)", "Tostadas integrales", "Jugo naranja"], "calories": 550, "protein": 35, "carbs": 60, "fat": 18, "emoji": "🌅"},
        {"time": "10:00", "meal": "Snack AM", "foods": ["Batido proteico", "Plátano", "Mantequilla de maní"], "calories": 400, "protein": 30, "carbs": 45, "fat": 12, "emoji": "🥤"},
        {"time": "13:00", "meal": "Almuerzo", "foods": ["Carne magra 200g", "Pasta integral", "Espinacas"], "calories": 700, "protein": 50, "carbs": 75, "fat": 15, "emoji": "🍽️"},
        {"time": "16:00", "meal": "Pre-Entrenamiento", "foods": ["Arroz con pollo", "Café negro"], "calories": 450, "protein": 35, "carbs": 55, "fat": 8, "emoji": "⚡"},
        {"time": "19:00", "meal": "Cena", "foods": ["Atún", "Batata", "Brócoli"], "calories": 500, "protein": 42, "carbs": 50, "fat": 10, "emoji": "🐟"},
    ],
    "MAINTENANCE": [
        {"time": "07:00", "meal": "Desayuno", "foods": ["Granola", "Leche", "Fruta"], "calories": 400, "protein": 15, "carbs": 55, "fat": 12, "emoji": "🌅"},
        {"time": "10:00", "meal": "Snack AM", "foods": ["Frutos secos", "Infusión"], "calories": 220, "protein": 7, "carbs": 18, "fat": 13, "emoji": "☕"},
        {"time": "13:00", "meal": "Almuerzo", "foods": ["Pollo o pescado", "Arroz o pasta", "Verduras"], "calories": 560, "protein": 38, "carbs": 60, "fat": 12, "emoji": "🍽️"},
        {"time": "16:00", "meal": "Snack PM", "foods": ["Yogurt", "Fruta"], "calories": 180, "protein": 8, "carbs": 28, "fat": 4, "emoji": "🍓"},
        {"time": "19:00", "meal": "Cena", "foods": ["Huevos", "Ensalada completa", "Pan integral"], "calories": 420, "protein": 28, "carbs": 40, "fat": 14, "emoji": "🥗"},
    ],
}

from app.models.diet_plan import DietPlan
from app.services.diet_calculator import calculate_diet_plan

@router.get("/plan")
def get_diet_plan(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if not current_user.profile:
        return {"error": "Perfil incompleto"}

    # Obtener el plan de dieta actual si existe
    plan = db.query(DietPlan).filter(DietPlan.user_id == current_user.id).first()
    
    # Calcular nuevos targets
    calcs = calculate_diet_plan(current_user.profile)
    
    if not plan:
        plan = DietPlan(
            user_id=current_user.id,
            daily_calories=calcs["daily_calories"],
            protein_target_g=calcs["protein_target_g"],
            carbs_target_g=calcs["carbs_target_g"],
            fat_target_g=calcs["fat_target_g"],
            medical_constraints=calcs["medical_constraints"]
        )
        db.add(plan)
    else:
        plan.daily_calories = calcs["daily_calories"]
        plan.protein_target_g = calcs["protein_target_g"]
        plan.carbs_target_g = calcs["carbs_target_g"]
        plan.fat_target_g = calcs["fat_target_g"]
        plan.medical_constraints = calcs["medical_constraints"]
        
    db.commit()
    db.refresh(plan)
    
    goal = current_user.profile.physical_goal or "MAINTENANCE"
    meals = MEAL_PLANS.get(goal, MEAL_PLANS["MAINTENANCE"])
    
    conds = str(plan.medical_constraints).lower()
    glucose_tips = []
    if "diabetes" in conds:
        glucose_tips.append("⚠️ Distribuye los carbohidratos uniformemente para evitar picos de glucosa")
        glucose_tips.append("✅ Prioriza alimentos con índice glucémico bajo")

    return {
        "goal": goal,
        "meals": meals,
        "diet_plan": {
            "daily_calories": plan.daily_calories,
            "protein_target_g": plan.protein_target_g,
            "carbs_target_g": plan.carbs_target_g,
            "fat_target_g": plan.fat_target_g
        },
        "totals": {
            "calories": sum(m["calories"] for m in meals),
            "protein": sum(m["protein"] for m in meals),
            "carbs": sum(m["carbs"] for m in meals),
            "fat": sum(m["fat"] for m in meals)
        },
        "glucose_tips": glucose_tips
    }
