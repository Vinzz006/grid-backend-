from fastapi import APIRouter, Body
from services.simulator import simulator
from services.support import alert_engine

router = APIRouter()


@router.get("/")
async def get_alerts():
    readings = simulator.get_current_readings()
    alerts = alert_engine.get_alerts(readings)
    return {
        "count":    len(alerts),
        "critical": sum(1 for a in alerts if a["severity"] == "critical" and not a["acknowledged"]),
        "warnings": sum(1 for a in alerts if a["severity"] == "warning"  and not a["acknowledged"]),
        "alerts":   alerts,
    }


@router.post("/acknowledge/{alert_id}")
async def acknowledge(alert_id: str):
    alert_engine.acknowledge(alert_id)
    return {"status": "acknowledged", "id": alert_id}
