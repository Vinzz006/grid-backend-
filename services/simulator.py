import math
import random
from datetime import datetime, timedelta


from services.config import get_settings

class EnergySimulator:
    def __init__(self):
        self._battery_soc = 65.0
        self._rng = random.Random(42)

    def _get_config(self):
        return get_settings()

    # ── generation curves ──────────────────────────────────────────────────────
    def _solar_factor(self, hour: float, seed: float = 0) -> float:
        if hour < 6.0 or hour > 20.0:
            return 0.0
        peak = math.exp(-0.5 * ((hour - 13.0) / 3.5) ** 2)
        cloud = 0.82 + 0.18 * abs(math.sin(seed * 0.37 + hour * 0.11))
        return max(0.0, peak * cloud)

    def _wind_factor(self, hour: float, seed: float = 0) -> float:
        base = 0.40 + 0.30 * math.sin(hour * 0.52 + 1.2 + seed * 0.13)
        noise = 0.10 * math.sin(hour * 3.7 + seed * 0.57)
        return max(0.05, min(1.0, base + noise))

    def _load_factor(self, hour: float) -> float:
        if hour < 6:
            return 0.28 + 0.04 * math.sin(hour)
        elif hour < 9:
            return 0.28 + (hour - 6) / 3.0 * 0.52
        elif hour < 17:
            return 0.82 + 0.08 * math.sin(hour * 0.8)
        elif hour < 20:
            return 0.70 + 0.06 * math.sin(hour)
        else:
            return max(0.28, 0.50 - (hour - 20) / 4.0 * 0.22)

    # ── live readings ──────────────────────────────────────────────────────────
    def get_current_readings(self) -> dict:
        conf = self._get_config()
        now = datetime.now()
        hour = now.hour + now.minute / 60.0

        solar_kw  = conf["solar_capacity"] * self._solar_factor(hour, seed=now.minute) * (0.90 + 0.10 * self._rng.random())
        wind_kw   = conf["wind_capacity"]  * self._wind_factor(hour,  seed=now.minute) * (0.85 + 0.15 * self._rng.random())
        load_kw   = conf["load_base"]      * self._load_factor(hour)                   * (0.95 + 0.05 * self._rng.random())

        solar_kw = max(0.0, solar_kw)
        wind_kw  = max(0.0, wind_kw)
        load_kw  = max(10.0, load_kw)
        renewable_total = solar_kw + wind_kw
        surplus = renewable_total - load_kw

        bat_charge = bat_discharge = 0.0
        if surplus > 5 and self._battery_soc < 95:
            bat_charge = min(surplus * 0.8, 30.0)
            self._battery_soc = min(100.0, self._battery_soc + bat_charge / 720.0)
        elif surplus < -5 and self._battery_soc > conf["battery_critical"]:
            bat_discharge = min(-surplus * 0.7, 25.0)
            self._battery_soc = max(0.0, self._battery_soc - bat_discharge / 720.0)

        grid_kw = load_kw - (renewable_total + bat_discharge - bat_charge)
        ren_pct = min(100.0, renewable_total / load_kw * 100) if load_kw > 0 else 100.0

        return {
            "timestamp": now.isoformat(),
            "solar_kw": round(solar_kw, 2),
            "wind_kw": round(wind_kw, 2),
            "load_kw": round(load_kw, 2),
            "battery_soc": round(self._battery_soc, 1),
            "battery_charge_rate": round(bat_charge, 2),
            "battery_discharge_rate": round(bat_discharge, 2),
            "grid_kw": round(grid_kw, 2),
            "renewable_pct": round(ren_pct, 1),
            "total_renewable_kw": round(renewable_total, 2),
        }

    # ── historical time-series ─────────────────────────────────────────────────
    def get_history(self, hours: int = 24) -> list:
        conf = self._get_config()
        now = datetime.now()
        history = []
        bat = 60.0

        for i in range(hours * 4):          # 15-min steps
            dt = now - timedelta(minutes=15 * (hours * 4 - i))
            h = dt.hour + dt.minute / 60.0
            s = (int(dt.timestamp()) % 9999) / 9999.0

            solar   = max(0.0, conf["solar_capacity"] * self._solar_factor(h, s) * (0.88 + 0.12 * math.sin(s * 7)))
            wind    = max(0.0, conf["wind_capacity"]  * self._wind_factor(h, s)  * (0.82 + 0.18 * math.sin(s * 11)))
            load    = max(8.0, conf["load_base"]      * self._load_factor(h)     * (0.94 + 0.06 * math.sin(s * 13)))
            ren     = solar + wind
            surplus = ren - load

            if surplus > 5 and bat < 95:
                bat = min(100.0, bat + min(surplus * 0.8, 30) / 240)
            elif surplus < -5 and bat > conf["battery_critical"]:
                bat = max(0.0,   bat - min(-surplus * 0.7, 25) / 240)

            grid    = max(0.0, load - ren)
            ren_pct = min(100.0, ren / load * 100) if load > 0 else 100.0

            history.append({
                "timestamp": dt.isoformat(),
                "solar_kw": round(solar, 2),
                "wind_kw": round(wind, 2),
                "load_kw": round(load, 2),
                "grid_kw": round(grid, 2),
                "renewable_kw": round(ren, 2),
                "battery_soc": round(bat, 1),
                "renewable_pct": round(ren_pct, 1),
            })
        return history

    # ── aggregate analytics ────────────────────────────────────────────────────
    def get_daily_totals(self, days: int = 7) -> list:
        conf = self._get_config()
        now = datetime.now()
        totals = []
        for d in range(days - 1, -1, -1):
            day = now - timedelta(days=d)
            peak_solar = conf["solar_capacity"] * self._solar_factor(13.0, d * 0.3) * 0.92
            peak_wind  = conf["wind_capacity"]  * self._wind_factor(10.0, d * 0.5)  * 0.88
            solar_kwh  = peak_solar * 7.2   # ~7.2 productive hrs
            wind_kwh   = peak_wind  * 18.0  # wind runs most of day
            load_kwh   = conf["load_base"] * 21.0
            grid_kwh   = max(0.0, load_kwh - solar_kwh - wind_kwh)
            totals.append({
                "date": day.strftime("%Y-%m-%d"),
                "label": day.strftime("%a %d"),
                "solar_kwh": round(solar_kwh, 1),
                "wind_kwh": round(wind_kwh, 1),
                "load_kwh": round(load_kwh, 1),
                "grid_kwh": round(grid_kwh, 1),
                "renewable_kwh": round(solar_kwh + wind_kwh, 1),
                "renewable_pct": round(min(100, (solar_kwh + wind_kwh) / load_kwh * 100), 1),
            })
        return totals


simulator = EnergySimulator()
