from fastapi import APIRouter
from services.simulator import simulator
from services.support import carbon_engine

router = APIRouter()


@router.get("/savings")
async def carbon_savings(range: str = "24h"):
    hours_map = {"24h": 24, "7d": 168, "30d": 720}
    history = simulator.get_history(hours_map.get(range, 24))
    data = carbon_engine.calculate(history)
    data["range"] = range
    return data


@router.get("/trend")
async def carbon_trend():
    """Daily CO2 saved for last 7 days."""
    days = simulator.get_daily_totals(7)
    result = []
    for d in days:
        ren_kwh  = d["renewable_kwh"]
        grid_kwh = d["grid_kwh"]
        result.append({
            "date":           d["date"],
            "label":          d["label"],
            "co2_saved_kg":   round(ren_kwh  * 0.82, 1),
            "co2_emitted_kg": round(grid_kwh * 0.82, 1),
            "renewable_pct":  d["renewable_pct"],
        })
    return result
