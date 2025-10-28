from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
# from backend.api_server import database
# from backend.api_server.models.sensor_data import SensorData

app = FastAPI(title="Blower H-1781 Monitoring API")

# database.Base.metadata.create_all(bind=database.engine)

# # Dependency tạo session DB
# def get_db():
#     db = database.SessionLocal()
#     try:
#         yield db
#     finally:
#         db.close()

@app.get("/")
def home():
    return {"message": "Blower H-1781 API running"}

# @app.get("/data")
# def get_data(db: Session = Depends(get_db)):
#     return db.query(SensorData).all()
