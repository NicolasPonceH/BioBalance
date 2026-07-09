from sqlalchemy import Column, Integer, Float, String, DateTime, JSON, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.db.database import Base

class DietPlan(Base):
    __tablename__ = "diet_plans"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    
    daily_calories = Column(Integer, nullable=False)
    protein_target_g = Column(Integer, nullable=False)
    carbs_target_g = Column(Integer, nullable=False)
    fat_target_g = Column(Integer, nullable=False)
    
    medical_constraints = Column(JSON, nullable=True)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())

    user = relationship("User", back_populates="diet_plan")
