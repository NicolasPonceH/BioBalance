from app.db.database import engine, Base
import app.models

print("Creando nuevas tablas...")
Base.metadata.create_all(bind=engine)
print("Tablas creadas correctamente.")
