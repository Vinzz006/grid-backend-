from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os

from routers import auth, energy, analytics, forecast, recommendations, carbon, alerts, settings, ai

app = FastAPI(title="GreenGrid AI API", version="1.0.0", docs_url="/api/docs")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router,            prefix="/api/auth",            tags=["auth"])
app.include_router(energy.router,          prefix="/api/energy",          tags=["energy"])
app.include_router(analytics.router,       prefix="/api/analytics",       tags=["analytics"])
app.include_router(forecast.router,        prefix="/api/forecast",        tags=["forecast"])
app.include_router(recommendations.router, prefix="/api/recommendations", tags=["recommendations"])
app.include_router(carbon.router,          prefix="/api/carbon",          tags=["carbon"])
app.include_router(alerts.router,          prefix="/api/alerts",          tags=["alerts"])
app.include_router(settings.router)
app.include_router(ai.router,              prefix="/api/ai",              tags=["ai"])

@app.get("/")
async def root():
    return {
        "status": "online",
        "service": "GreenGrid AI Backend API",
        "version": "1.0.0",
        "documentation": "/api/docs"
    }

@app.get("/health")
async def health():
    return {"status": "ok", "service": "GreenGrid AI"}
