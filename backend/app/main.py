"""RetailPulse FastAPI application."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import dashboard, forecast, alerts, insights, report
from app.routers import visuals

app = FastAPI(title="RetailPulse API", version="1.0.0")

# Allow frontend to talk to backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(dashboard.router, prefix="/api")
app.include_router(forecast.router, prefix="/api")
app.include_router(alerts.router, prefix="/api")
app.include_router(insights.router, prefix="/api")
app.include_router(report.router, prefix="/api")
app.include_router(visuals.router, prefix="/api")


@app.get("/")
def root():
    return {"name": "RetailPulse", "status": "online", "version": "1.0.0"}
