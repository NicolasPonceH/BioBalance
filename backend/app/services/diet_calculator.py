from app.models.user_profile import UserProfile
from app.models.diet_plan import DietPlan

def calculate_bmr(weight_kg: float, height_cm: float, age_years: int, gender: str) -> float:
    """Mifflin-St Jeor Equation"""
    # Men: (10 x weight in kg) + (6.25 x height in cm) - (5 x age in years) + 5
    # Women: (10 x weight in kg) + (6.25 x height in cm) - (5 x age in years) - 161
    if gender.upper() == 'MALE':
        return (10 * weight_kg) + (6.25 * height_cm) - (5 * age_years) + 5
    else:
        return (10 * weight_kg) + (6.25 * height_cm) - (5 * age_years) - 161

def get_activity_multiplier(activity_level: str) -> float:
    multipliers = {
        'SEDENTARY': 1.2,
        'MODERATE': 1.55,
        'ACTIVE': 1.725,
        'VERY_ACTIVE': 1.9,
    }
    return multipliers.get(activity_level.upper(), 1.2)

def calculate_diet_plan(profile: UserProfile, age_years: int = 30) -> dict:
    """
    Given a UserProfile, calculate the optimal diet plan.
    (Assuming age_years=30 since we have DOB in profile but we just take an estimate if simpler,
     let's calculate exactly if possible, for now default 30 as fallback)
    """
    import datetime
    
    # Calculate age if possible
    if profile.date_of_birth:
        today = datetime.date.today()
        dob = profile.date_of_birth
        age_years = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
    
    bmr = calculate_bmr(profile.weight_kg, profile.height_cm, age_years, profile.gender or 'FEMALE')
    tdee = bmr * get_activity_multiplier(profile.activity_level or 'SEDENTARY')
    
    goal = (profile.physical_goal or 'MAINTENANCE').upper()
    
    # Apply goal modifier
    if goal == 'WEIGHT_LOSS':
        daily_calories = tdee - 500  # 500 kcal deficit
    elif goal == 'MUSCLE_GAIN':
        daily_calories = tdee + 300  # 300 kcal surplus
    else:
        daily_calories = tdee
        
    daily_calories = int(round(daily_calories))
    
    # Macros split
    # Standard: 30% Protein, 40% Carbs, 30% Fat
    # Wait, 1g protein = 4 kcal, 1g carb = 4 kcal, 1g fat = 9 kcal
    protein_cals = daily_calories * 0.30
    carbs_cals = daily_calories * 0.40
    fat_cals = daily_calories * 0.30
    
    if goal == 'MUSCLE_GAIN':
        # More carbs/protein logic could be applied here
        pass
    
    protein_g = int(round(protein_cals / 4))
    carbs_g = int(round(carbs_cals / 4))
    fat_g = int(round(fat_cals / 9))
    
    medical_constraints = profile.medical_conditions or []

    return {
        "daily_calories": daily_calories,
        "protein_target_g": protein_g,
        "carbs_target_g": carbs_g,
        "fat_target_g": fat_g,
        "medical_constraints": medical_constraints
    }
