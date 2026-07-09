from sqlalchemy import Column, Integer, Float, String, Date, JSON, ForeignKey
from sqlalchemy.orm import relationship
from app.db.database import Base

class UserProfile(Base):
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    
    height_cm = Column(Float, nullable=False)
    weight_kg = Column(Float, nullable=False)
    date_of_birth = Column(Date, nullable=False)
    gender = Column(String(20)) # 'MALE', 'FEMALE', 'OTHER'
    physical_goal = Column(String(50)) # 'WEIGHT_LOSS', 'MAINTENANCE', 'MUSCLE_GAIN'
    activity_level = Column(String(50)) # 'SEDENTARY', 'MODERATE', 'ACTIVE', 'VERY_ACTIVE'
    medical_conditions = Column(JSON, nullable=True) # e.g. ["diabetes_type_2", "hypertension"]

    user = relationship("User", back_populates="profile")
