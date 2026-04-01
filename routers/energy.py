from fastapi import APIRouter
from services.simulator import simulator

router = APIRouter()


@router.get("/realtime")
async def realtime():
    return simulator.get_current_readings()


@router.get("/flow")
async def flow():
    r = simulator.get_current_readings()
    solar = r["solar_kw"]
    wind  = r["wind_kw"]
    load  = r["load_kw"]
    bat_c = r["battery_charge_rate"]
    bat_d = r["battery_discharge_rate"]
    grid  = r["grid_kw"]

    flows = []
    # Solar → Load
    s2l = min(solar, load)
    if s2l > 0.5:
        flows.append({"from": "solar", "to": "load", "kw": round(s2l, 1)})
    # Wind → Load
    w2l = min(wind, max(0, load - solar))
    if w2l > 0.5:
        flows.append({"from": "wind", "to": "load", "kw": round(w2l, 1)})
    # Battery → Load
    if bat_d > 0.5:
        flows.append({"from": "battery", "to": "load", "kw": round(bat_d, 1)})
    # Grid → Load
    if grid > 0.5:
        flows.append({"from": "grid", "to": "load", "kw": round(grid, 1)})
    # Solar → Battery
    if bat_c > 0.5:
        flows.append({"from": "solar", "to": "battery", "kw": round(bat_c, 1)})
    # Load → Grid (export)
    if grid < -0.5:
        flows.append({"from": "solar", "to": "grid", "kw": round(abs(grid), 1)})

    return {**r, "flows": flows}


@router.get("/history")
async def history(range: str = "24h"):
    hours_map = {"24h": 24, "7d": 168, "30d": 720}
    return simulator.get_history(hours_map.get(range, 24))
