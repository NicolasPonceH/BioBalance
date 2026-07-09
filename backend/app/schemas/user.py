from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Dict, Any
from datetime import date, datetime

class UserProfileBase(BaseModel):
    height_cm: float = Field(..., gt=0, description="Altura en cm")
    weight_kg: float = Field(..., gt=0, description="Peso en kg")
    date_of_birth: date
    gender: str
    physical_goal: str
    activity_level: str
    medical_conditions: Optional[List[str]] = []

class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8)
    first_name: str
    last_name: str
    profile: UserProfileBase

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserProfileResponse(UserProfileBase):
    id: int
    user_id: int

    class Config:
        from_attributes = True

class UserResponse(BaseModel):
    id: int
    email: EmailStr
    first_name: str
    last_name: str
    is_active: bool
    created_at: datetime
    profile: Optional[UserProfileResponse] = None

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str
