from fastapi import APIRouter
from services.simulator import simulator
from services.optimizer import optimizer

router = APIRouter()


@router.get("/")
async def get_recommendations():
    readings = simulator.get_current_readings()
    recs = optimizer.get_recommendations(readings)
    return {
        "timestamp": readings["timestamp"],
        "count": len(recs),
        "recommendations": recs,
    }
