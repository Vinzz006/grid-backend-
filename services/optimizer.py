import math
from datetime import datetime


class EnergyOptimizer:
    SOLAR_CAP = 150.0
    PEAK_TARIFF = 12.0     # ₹/kWh
    OFFPEAK_TARIFF = 4.5   # ₹/kWh
    FEEDIN_TARIFF = 6.0    # ₹/kWh
    PEAK_HOURS = [(7, 9), (18, 21)]

    def _is_peak(self, h: int) -> bool:
        return any(s <= h < e for s, e in self.PEAK_HOURS)

    def _expected_solar(self, h: float) -> float:
        if h < 6 or h > 20:
            return 0.0
        return self.SOLAR_CAP * math.exp(-0.5 * ((h - 13.0) / 3.5) ** 2)

    def get_recommendations(self, r: dict) -> list:
        now = datetime.now()
        h = now.hour
        solar   = r.get("solar_kw", 0)
        wind    = r.get("wind_kw", 0)
        soc     = r.get("battery_soc", 50)
        grid    = r.get("grid_kw", 0)
        load    = r.get("load_kw", 80)
        ren_pct = r.get("renewable_pct", 0)
        ren     = solar + wind
        recs    = []

        # ── critical battery ──────────────────────────────────────
        if soc < 20:
            recs.append({
                "id": "bat_critical", "priority": "critical",
                "category": "Battery", "icon": "battery-warning",
                "title": "Battery Level Critical",
                "description": f"Battery SOC is at {soc:.0f}% — below safe minimum. Deep discharge risk detected. Initiate emergency charging immediately.",
                "saving": None, "saving_label": None,
                "action": "Enable emergency charge mode",
                "impact": "High",
            })
        elif soc < 35:
            recs.append({
                "id": "bat_low", "priority": "high",
                "category": "Battery", "icon": "battery-low",
                "title": "Battery Charge Low",
                "description": f"Battery at {soc:.0f}%. Recommend charging during next solar peak (10 AM–2 PM) to restore backup capacity.",
                "saving": None, "saving_label": None,
                "action": "Schedule battery top-up",
                "impact": "Medium",
            })

        # ── charge battery from solar surplus ────────────────────
        if solar > 90 and soc < 75:
            save = round((100 - soc) / 100 * 200 * (self.PEAK_TARIFF - self.OFFPEAK_TARIFF), 0)
            recs.append({
                "id": "bat_charge", "priority": "high",
                "category": "Battery", "icon": "charging",
                "title": "Charge Battery — Solar Surplus Available",
                "description": f"Solar generating {solar:.0f} kW with {soc:.0f}% battery SOC. Storing surplus now avoids ₹{self.PEAK_TARIFF}/kWh grid charges during evening peak.",
                "saving": save, "saving_label": f"₹{save:.0f} potential savings",
                "action": "Set battery to MAX CHARGE",
                "impact": "High",
            })

        # ── discharge during peak ─────────────────────────────────
        if self._is_peak(h) and soc > 45 and grid > 10:
            save = round(grid * self.PEAK_TARIFF, 0)
            recs.append({
                "id": "bat_discharge", "priority": "high",
                "category": "Battery", "icon": "zap",
                "title": "Discharge Battery — Peak Tariff Active",
                "description": f"Grid tariff is ₹{self.PEAK_TARIFF}/kWh (peak hours). Battery has {soc:.0f}% SOC — discharging saves ₹{save:.0f}/hr vs grid import.",
                "saving": save, "saving_label": f"₹{save:.0f}/hr saved",
                "action": "Enable peak-shaving discharge",
                "impact": "High",
            })

        # ── load shifting ─────────────────────────────────────────
        if self._is_peak(h) and grid > 35:
            save = round(grid * 3.5, 0)
            recs.append({
                "id": "load_shift", "priority": "medium",
                "category": "Load Management", "icon": "clock",
                "title": "Shift Heavy Loads to Off-Peak",
                "description": f"Grid import at {grid:.0f} kW during peak hours costs ₹{self.PEAK_TARIFF}/kWh. Deferring HVAC, EV charging & washery equipment to 11 PM–5 AM saves significantly.",
                "saving": save, "saving_label": f"₹{save:.0f}/hr saved",
                "action": "Schedule loads after 11 PM",
                "impact": "High",
            })

        # ── solar underperformance ────────────────────────────────
        exp = self._expected_solar(h)
        if 9 <= h <= 15 and exp > 30 and solar < exp * 0.70:
            eff = round(solar / exp * 100, 0)
            potential = round((exp - solar) * 8.0, 0)
            recs.append({
                "id": "solar_check", "priority": "medium",
                "category": "Maintenance", "icon": "sun",
                "title": "Solar Panels Underperforming",
                "description": f"Current output ({solar:.0f} kW) is {eff:.0f}% of expected ({exp:.0f} kW). Dust, shading, or inverter faults may be causing losses.",
                "saving": potential, "saving_label": f"₹{potential:.0f}/day recovery possible",
                "action": "Schedule panel inspection & cleaning",
                "impact": "Medium",
            })

        # ── grid export opportunity ────────────────────────────────
        if ren > load * 1.15 and soc > 80:
            surplus = round(ren - load, 1)
            earn = round(surplus * self.FEEDIN_TARIFF, 0)
            recs.append({
                "id": "export", "priority": "medium",
                "category": "Grid", "icon": "upload",
                "title": "Export Surplus to Grid",
                "description": f"Renewable generation ({ren:.0f} kW) exceeds campus load ({load:.0f} kW) with full battery. Export {surplus:.0f} kW surplus at ₹{self.FEEDIN_TARIFF}/kWh feed-in tariff.",
                "saving": earn, "saving_label": f"₹{earn:.0f}/hr revenue",
                "action": "Enable grid export on inverter",
                "impact": "Medium",
            })

        # ── wind low power ─────────────────────────────────────────
        if wind < 15 and 8 <= h <= 20:
            recs.append({
                "id": "wind_low", "priority": "low",
                "category": "Generation", "icon": "wind",
                "title": "Wind Output Below Forecast",
                "description": f"Wind turbines generating only {wind:.0f} kW. Verify yaw alignment, check pitch control, and inspect for any obstructions.",
                "saving": None, "saving_label": None,
                "action": "Inspect turbine yaw & pitch system",
                "impact": "Low",
            })

        # ── optimal fallback ───────────────────────────────────────
        if not recs:
            recs.append({
                "id": "optimal", "priority": "info",
                "category": "System", "icon": "check-circle",
                "title": "System Operating Optimally",
                "description": f"All parameters in range. Renewable coverage: {ren_pct:.0f}%. Battery: {soc:.0f}%. Grid dependency is minimal.",
                "saving": None, "saving_label": None,
                "action": "No action required",
                "impact": "None",
            })

        priority_order = {"critical": 0, "high": 1, "medium": 2, "low": 3, "info": 4}
        recs.sort(key=lambda x: priority_order.get(x["priority"], 9))
        return recs


optimizer = EnergyOptimizer()
