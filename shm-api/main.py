from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routers import masts, acceleration,imu,analysis

app = FastAPI(title="SHM API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_methods=["GET"],
    allow_headers=["*"],
)

app.include_router(masts.router)
app.include_router(acceleration.router)
app.include_router(imu.router)
app.include_router(analysis.router)