import math
from datetime import datetime, timedelta


class EnergyForecaster:
    SOLAR_CAPACITY = 150.0
    WIND_CAPACITY = 80.0
    LOAD_BASE = 100.0

    def _solar(self, hour: float, day_off: float = 0) -> float:
        if hour < 6 or hour > 20:
            return 0.0
        peak = math.exp(-0.5 * ((hour - 13.0) / 3.5) ** 2)
        seasonal = 0.88 + 0.12 * math.cos(day_off * 0.08)
        return max(0.0, peak * seasonal)

    def _wind(self, hour: float, day_off: float = 0) -> float:
        b = 0.40 + 0.28 * math.sin(hour * 0.52 + 1.2 + day_off * 0.25)
        n = 0.08 * math.sin(hour * 3.7 + day_off * 0.9)
        return max(0.08, min(0.92, b + n))

    def _load(self, hour: float) -> float:
        if hour < 6:
            return 0.28
        elif hour < 9:
            return 0.28 + (hour - 6) / 3.0 * 0.52
        elif hour < 17:
            return 0.82 + 0.06 * math.sin(hour * 0.8)
        elif hour < 20:
            return 0.72
        else:
            return max(0.28, 0.50 - (hour - 20) / 4.0 * 0.22)

    def get_48h_forecast(self) -> list:
        now = datetime.now()
        result = []
        for i in range(49):
            dt = now + timedelta(hours=i)
            h = dt.hour + dt.minute / 60.0
            d = i / 24.0
            unc = 0.04 + 0.008 * i   # grows with horizon

            sf = self._solar(h, d)
            wf = self._wind(h, d)
            lf = self._load(h)

            s = self.SOLAR_CAPACITY * sf
            w = self.WIND_CAPACITY * wf
            l = self.LOAD_BASE * lf

            bat_soc = 50 + 35 * math.sin((h - 6) * math.pi / 14) if 6 < h < 20 else 45.0
            bat_soc = max(20.0, min(95.0, bat_soc))

            result.append({
                "timestamp": dt.isoformat(),
                "label": dt.strftime("%H:%M") if i < 24 else dt.strftime("%a %H:%M"),
                "hour_offset": i,
                "solar_kw": round(s, 1),
                "solar_low": round(s * (1 - unc * 2), 1),
                "solar_high": round(s * (1 + unc * 1.5), 1),
                "wind_kw": round(w, 1),
                "wind_low": round(w * (1 - unc * 3), 1),
                "wind_high": round(w * (1 + unc * 2.5), 1),
                "demand_kw": round(l, 1),
                "demand_low": round(l * (1 - unc), 1),
                "demand_high": round(l * (1 + unc), 1),
                "battery_soc": round(bat_soc, 1),
                "net_renewable": round(s + w - l, 1),
            })
        return result


forecaster = EnergyForecaster()
