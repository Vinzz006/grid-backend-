from datetime import datetime
from typing import List


class AlertEngine:
    GRID_CO2 = 0.82   # kg CO2/kWh  (India grid avg)

    def __init__(self):
        self._ack: set = set()

    def acknowledge(self, alert_id: str):
        self._ack.add(alert_id)

    def _make(self, aid, severity, title, msg, ts=None) -> dict:
        return {
            "id": aid,
            "severity": severity,
            "title": title,
            "message": msg,
            "timestamp": (ts or datetime.now()).isoformat(),
            "acknowledged": aid in self._ack,
        }

    def get_alerts(self, readings: dict) -> List[dict]:
        now = datetime.now()
        h   = now.hour
        solar  = readings.get("solar_kw", 0)
        soc    = readings.get("battery_soc", 50)
        grid   = readings.get("grid_kw", 0)
        ren_pct= readings.get("renewable_pct", 0)
        alerts = []

        # ── live conditions ────────────────────────────────────────
        if soc < 18:
            alerts.append(self._make("bat_critical","critical",
                "⚡ Battery Level Critical",
                f"Battery SOC at {soc:.0f}% — deep discharge risk. Emergency charge required."))
        elif soc < 35:
            alerts.append(self._make("bat_low","warning",
                "🔋 Battery Level Low",
                f"Battery SOC at {soc:.0f}% — below 35% threshold. Charge recommended."))

        if grid > 75:
            alerts.append(self._make("grid_high","critical",
                "⚠️ Grid Import Excessive",
                f"Importing {grid:.0f} kW from grid — exceeds 75 kW limit. Renewable shortfall detected."))
        elif grid > 50:
            alerts.append(self._make("grid_warn","warning",
                "🔌 High Grid Dependency",
                f"Grid import at {grid:.0f} kW. Consider battery discharge or load reduction."))

        if 9 <= h <= 16 and solar < 20:
            alerts.append(self._make("solar_low","warning",
                "☀️ Low Solar Generation",
                f"Solar output ({solar:.0f} kW) critically low during peak sun hours. Check panels & inverter."))

        if grid < -15:
            alerts.append(self._make("export_active","info",
                "📤 Grid Export Active",
                f"Exporting {abs(grid):.0f} kW surplus renewable energy to utility grid."))

        if ren_pct > 95:
            alerts.append(self._make("ren_excellent","info",
                "🌱 100% Renewable Operation",
                f"Campus running on {ren_pct:.0f}% renewable energy. Outstanding performance!"))

        # ── seeded historical alerts ───────────────────────────────
        hist = [
            self._make("hist_maint","warning",
                "🔧 Wind Turbine #2 Vibration Alert",
                "Anomalous vibration detected on Turbine #2 bearing. Scheduled for next maintenance window.",
                now.replace(hour=8, minute=17)),
            self._make("hist_full","info",
                "✅ Battery Fully Charged",
                "Battery bank reached 100% SOC. System switched to grid export mode.",
                now.replace(hour=13, minute=42)),
            self._make("hist_storm","warning",
                "🌩️ Weather: Storm Alert",
                "High-wind storm forecast for tonight (wind >60 km/h). Turbines will auto-feather above 50 km/h.",
                now.replace(hour=9, minute=5)),
            self._make("hist_inv","info",
                "🔄 Inverter Firmware Updated",
                "Solar inverter firmware updated to v4.2.1. Efficiency improved by ~1.2%.",
                now.replace(hour=6, minute=30)),
        ]
        for a in hist:
            a["acknowledged"] = True

        alerts += hist
        sev_order = {"critical": 0, "warning": 1, "info": 2}
        alerts.sort(key=lambda x: (x["acknowledged"], sev_order.get(x["severity"], 9)))
        return alerts


class CarbonEngine:
    GRID_CO2 = 0.82  # kg CO2/kWh

    def calculate(self, history: list) -> dict:
        ren_kwh  = sum(h["renewable_kw"] * 0.25 for h in history)
        grid_kwh = sum(h["grid_kw"] * 0.25 for h in history)
        load_kwh = sum(h["load_kw"] * 0.25 for h in history)

        co2_saved = ren_kwh * self.GRID_CO2
        co2_emit  = grid_kwh * self.GRID_CO2
        ren_pct   = min(100.0, ren_kwh / max(1, load_kwh) * 100)
        cost_saved= ren_kwh * 8.5   # ₹8.5/kWh avoided

        return {
            "co2_saved_kg":         round(co2_saved, 1),
            "co2_emitted_kg":       round(co2_emit, 1),
            "co2_saved_annual_t":   round(co2_saved / 1000 * 365, 1),
            "renewable_kwh":        round(ren_kwh, 1),
            "grid_kwh":             round(grid_kwh, 1),
            "load_kwh":             round(load_kwh, 1),
            "renewable_pct":        round(ren_pct, 1),
            "trees_equivalent":     round(co2_saved / 21.7, 0),
            "cost_saved_inr":       round(cost_saved, 0),
            "cars_off_road_equiv":  round(co2_saved / 1000 * 0.21, 2),
        }


alert_engine  = AlertEngine()
carbon_engine = CarbonEngine()
