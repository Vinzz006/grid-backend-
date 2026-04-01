from fastapi import APIRouter
from services.simulator import simulator

router = APIRouter()


@router.get("/daily")
async def daily(days: int = 7):
    return simulator.get_daily_totals(min(days, 30))


@router.get("/hourly")
async def hourly():
    """Last 24h in 15-min buckets."""
    return simulator.get_history(24)


@router.get("/summary")
async def summary():
    history = simulator.get_history(24)
    if not history:
        return {}
    solar_total   = sum(h["solar_kw"]     * 0.25 for h in history)
    wind_total    = sum(h["wind_kw"]      * 0.25 for h in history)
    load_total    = sum(h["load_kw"]      * 0.25 for h in history)
    grid_total    = sum(h["grid_kw"]      * 0.25 for h in history)
    ren_total     = solar_total + wind_total
    ren_pct       = min(100.0, ren_total / max(1, load_total) * 100)
    return {
        "period": "Last 24 hours",
        "solar_kwh":      round(solar_total, 1),
        "wind_kwh":       round(wind_total, 1),
        "load_kwh":       round(load_total, 1),
        "grid_kwh":       round(grid_total, 1),
        "renewable_kwh":  round(ren_total, 1),
        "renewable_pct":  round(ren_pct, 1),
        "solar_pct":      round(solar_total / max(1, load_total) * 100, 1),
        "wind_pct":       round(wind_total  / max(1, load_total) * 100, 1),
        "grid_pct":       round(grid_total  / max(1, load_total) * 100, 1),
        "cost_saved_inr": round(ren_total * 8.5, 0),
    }
