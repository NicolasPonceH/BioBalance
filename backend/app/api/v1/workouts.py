from fastapi import APIRouter, Depends
from app.api.deps import get_current_user
from app.models.user import User

router = APIRouter()

WORKOUT_PLANS = {
    "SEDENTARY": {
        "level": "Principiante",
        "duration": "30 min",
        "routines": [
            {"name": "Caminata activa", "sets": "1", "reps": "30 min continuo", "emoji": "🚶", "muscles": "Cardiovascular"},
            {"name": "Sentadillas asistidas", "sets": "3", "reps": "10", "emoji": "🦵", "muscles": "Cuádriceps, Glúteos"},
            {"name": "Flexiones en rodillas", "sets": "3", "reps": "8", "emoji": "💪", "muscles": "Pecho, Tríceps"},
            {"name": "Plancha", "sets": "3", "reps": "20 seg", "emoji": "🧘", "muscles": "Core"},
        ]
    },
    "MODERATE": {
        "level": "Intermedio",
        "duration": "45 min",
        "routines": [
            {"name": "Carrera ligera", "sets": "1", "reps": "15 min", "emoji": "🏃", "muscles": "Cardiovascular"},
            {"name": "Sentadillas con peso corporal", "sets": "4", "reps": "15", "emoji": "🦵", "muscles": "Cuádriceps, Glúteos"},
            {"name": "Press de pecho con mancuernas", "sets": "4", "reps": "12", "emoji": "💪", "muscles": "Pecho"},
            {"name": "Remo con mancuerna", "sets": "3", "reps": "12", "emoji": "🏋️", "muscles": "Espalda"},
            {"name": "Plancha lateral", "sets": "3", "reps": "30 seg", "emoji": "🧘", "muscles": "Core Oblicuo"},
        ]
    },
    "ACTIVE": {
        "level": "Avanzado",
        "duration": "60 min",
        "routines": [
            {"name": "HIIT Sprint", "sets": "6", "reps": "30 seg / 30 seg descanso", "emoji": "⚡", "muscles": "Cardiovascular, Piernas"},
            {"name": "Sentadillas con barra", "sets": "5", "reps": "8 (80% 1RM)", "emoji": "🏋️", "muscles": "Cuádriceps, Glúteos, Core"},
            {"name": "Peso muerto", "sets": "4", "reps": "6", "emoji": "💪", "muscles": "Cadena posterior"},
            {"name": "Press militar", "sets": "4", "reps": "10", "emoji": "🦾", "muscles": "Hombros, Tríceps"},
            {"name": "Dominadas", "sets": "3", "reps": "Max", "emoji": "🤸", "muscles": "Espalda, Bíceps"},
        ]
    },
    "VERY_ACTIVE": {
        "level": "Élite / Atleta",
        "duration": "90 min",
        "routines": [
            {"name": "Calentamiento dinámico", "sets": "1", "reps": "15 min", "emoji": "🔥", "muscles": "Full body"},
            {"name": "Sentadillas pesadas", "sets": "6", "reps": "5 (90% 1RM)", "emoji": "🏋️", "muscles": "Cuádriceps, Core"},
            {"name": "Peso muerto rumano", "sets": "5", "reps": "6", "emoji": "💪", "muscles": "Isquiotibiales"},
            {"name": "Press banca con barra", "sets": "5", "reps": "5", "emoji": "🦾", "muscles": "Pecho, Tríceps"},
            {"name": "Sprint en escaleras", "sets": "8", "reps": "20 escalones", "emoji": "⚡", "muscles": "Cardiovascular"},
            {"name": "Abdominales en rueda", "sets": "4", "reps": "12", "emoji": "🧘", "muscles": "Core profundo"},
        ]
    }
}

@router.get("/today")
def get_today_workout(current_user: User = Depends(get_current_user)):
    level = current_user.profile.activity_level if current_user.profile else "MODERATE"
    plan = WORKOUT_PLANS.get(level, WORKOUT_PLANS["MODERATE"])
    return {"activity_level": level, **plan}
