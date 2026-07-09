from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "BioBalance API"
    SQLALCHEMY_DATABASE_URI: str = "mysql+pymysql://root@localhost/biobalance"
    SECRET_KEY: str = "super_secret_key"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days
    GEMINI_API_KEY: str = ""
    USDA_API_KEY: str = ""
    EDAMAM_APP_ID: str = ""
    EDAMAM_APP_KEY: str = ""
    CLARIFAI_PAT: str = ""

    class Config:
        env_file = ".env"

settings = Settings()
