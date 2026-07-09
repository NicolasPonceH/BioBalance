from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional, Dict, Any

from app.db.database import get_db
from app.models.user import User
from app.api.deps import get_current_user
from app.services.local_vision import analyze_food_image_local
from app.models.food_log import FoodLog
from app.models.user_profile import UserProfile

router = APIRouter()

class ScanRequest(BaseModel):
    image_base64: str

class MacrosDetail(BaseModel):
    calories: int
    protein: int
    carbs: int
    fat: int

class ScanResponse(BaseModel):
    food: str
    macros: MacrosDetail
    recommendations: List[str]
    ingredients: Optional[List[str]] = []
    portion: Optional[str] = ""
    substitutions: Optional[List[Dict[str, Any]]] = []
    diet_compatibility: Optional[str] = "MEDIO"
    diet_compatibility_reason: Optional[str] = ""
    impact_on_goal: Optional[str] = ""
    daily_calories_pct: Optional[int] = 0
    calories_remaining: Optional[int] = 0
    calorie_verdict: Optional[str] = "DESCONOCIDO"
    calorie_verdict_detail: Optional[str] = ""
    cuisine_type: Optional[str] = ""
    medical_alerts: Optional[List[str]] = []

from app.models.food_log import FoodLog

@router.post("/", response_model=ScanResponse)
def scan_meal(
    request: ScanRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    result = analyze_food_image_local(request.image_base64, current_user.profile)
    
    # Save to db if successful
    if result.get("food") and result.get("food") != "Error de servicio vision":
        macros = result.get("macros", {})
        food_log = FoodLog(
            user_id=current_user.id,
            food_name=result["food"],
            calories=macros.get("calories", 0),
            protein=macros.get("protein", 0),
            carbs=macros.get("carbs", 0),
            fat=macros.get("fat", 0),
            ingredients=result.get("ingredients", [])
        )
        db.add(food_log)
        db.commit()
        db.refresh(food_log)
        
    return result
