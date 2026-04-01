from fastapi import APIRouter
from services.forecaster import forecaster

router = APIRouter()


@router.get("/48h")
async def forecast_48h():
    return forecaster.get_48h_forecast()


@router.get("/summary")
async def forecast_summary():
    data = forecaster.get_48h_forecast()
    next24 = data[:24]
    next24h2 = data[24:48]

    def avg(lst, key):
        vals = [x[key] for x in lst]
        return round(sum(vals) / len(vals), 1) if vals else 0

    return {
        "next_24h": {
            "avg_solar_kw":  avg(next24,   "solar_kw"),
            "avg_wind_kw":   avg(next24,   "wind_kw"),
            "avg_demand_kw": avg(next24,   "demand_kw"),
            "peak_solar_kw": round(max(x["solar_kw"] for x in next24), 1),
            "peak_wind_kw":  round(max(x["wind_kw"]  for x in next24), 1),
        },
        "next_48h": {
            "avg_solar_kw":  avg(next24h2, "solar_kw"),
            "avg_wind_kw":   avg(next24h2, "wind_kw"),
            "avg_demand_kw": avg(next24h2, "demand_kw"),
        },
    }
