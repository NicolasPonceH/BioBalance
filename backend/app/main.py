from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.db.database import engine, Base
from app.api.v1.auth import router as auth_router
from app.api.v1.scan import router as scan_router
from app.api.v1.telemetry import router as telemetry_router
from app.api.v1.diet import router as diet_router
from app.api.v1.workouts import router as workouts_router

from app.models import user, user_profile, food_log, diet_plan # Ensures tables are created
Base.metadata.create_all(bind=engine)

app = FastAPI(title="BioBalance API", version="1.0.0")

# Set up CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins in development
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

@app.get("/api/ping")
def ping():
    return {"status": "ok", "message": "Pong!"}

app.include_router(auth_router, prefix="/api/v1/auth", tags=["Auth"])
app.include_router(scan_router, prefix="/api/v1/scan", tags=["AI Scanner"])
app.include_router(telemetry_router, prefix="/api/v1/telemetry", tags=["Telemetry"])
app.include_router(diet_router, prefix="/api/v1/diet", tags=["Diet"])
app.include_router(workouts_router, prefix="/api/v1/workouts", tags=["Workouts"])
