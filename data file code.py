# =========================================================
# MP003 - APPLIANCE LOAD DATA (from your LaTeX table)
# name, qty, watts, watts_per_day, run_time_hr
# =========================================================
appliances = [
    ("Fridge", 1, 75, 1800, 24),
    ("Television set", 1, 65, 520, 8),
    ("Microwave", 1, 700, 2100, 3),
    ("WiFi router", 1, 9, 216, 24),
    ("Iron box", 1, 1100, 1100, 1),
    ("Smart TV box", 1, 10, 30, 3),
    ("Washing machine", 1, 440, 660, 1.5),
    ("Dispenser", 1, 122.5, 612.5, 5),
    ("DStv decoder", 1, 19, 95, 5),
    ("Fryer", 1, 1900, 2850, 1.5),
    ("Piano", 1, 1.5, 0.75, 0.5),
    ("Hand mixer", 1, 260, 117, 0.45),
    ("Toaster", 1, 750, 337.5, 0.45),
    ("Blender", 1, 300, 150, 0.5),
    ("Sandwich maker", 1, 700, 350, 0.5),
    ("Water pump", 1, 550, 412.5, 0.75),
    ("Stereo", 2, 350, 350, 1),
    ("Chargers", 7, 393.75, 393.75, 1.5),
    ("Bulbs", 20, 40, 480, 6),
    ("Security lights", 2, 190, 1140, 12),
]

print("APPLIANCE LOAD DATA")
print("="*60)
print("Appliance | Qty | Watts | Watts/day | Hours")
for name, qty, watts, wh_day, hours in appliances:
    print(name, "|", qty, "|", watts, "|", wh_day, "|", hours)

# Totals from your LaTeX table
total_watts = 7745.75
daily_wh = 12095
print("="*60)
print("TOTAL Watts:", total_watts, "W")
print("TOTAL Daily Energy:", daily_wh, "Wh/day")

# =========================================================
# SYSTEM DESIGN PARAMETERS (from your LaTeX table)
# =========================================================
sun_hours = 5.3       # hours/day in Kenya
system_voltage_ac = 240  # volts, household
battery_voltage = 48  # volts, battery bank
dod = 0.8             # 80% - lithium
autonomy = 2          # days
inverter_eff = 0.92   # 92%
battery_eff = 0.95    # 95%
safety_margin = 1.20  # 20% - for future loads + aging
derating = 0.80       # 0.80 = multiply by 1.25

print()
print("SYSTEM DESIGN PARAMETERS")
print("="*60)
print("Peak sun hours:", sun_hours, "hrs/day")
print("System voltage (AC):", system_voltage_ac, "V")
print("Battery voltage (DC):", battery_voltage, "V")
print("Depth of discharge:", dod * 100, "%")
print("Days of autonomy:", autonomy, "days")
print("Inverter efficiency:", inverter_eff * 100, "%")
print("Battery efficiency:", battery_eff * 100, "%")
print("Safety margin: 20%")
print("Derating factor:", derating)

# =========================================================
# CALCULATIONS - no imports, we do ceil by hand
# =========================================================
# Helper to round UP without using math.ceil
def round_up(x):
    whole = int(x)
    if x == whole:
        return whole
    else:
        return whole + 1

# 1. Panel size
panel_w = daily_wh / (sun_hours * derating)
panel_w_safe = panel_w * safety_margin
panel_size_w = 550
panels_needed = round_up(panel_w_safe / panel_size_w)

# 2. Battery size
battery_kwh_needed = (daily_wh * autonomy) / dod / 1000
battery_kwh_each = 5.12  # 25.6V 200Ah lithium
batteries_needed = round_up(battery_kwh_needed / battery_kwh_each)
battery_ah_needed = (daily_wh * autonomy) / (dod * battery_voltage)

# 3. Inverter size
inverter_w = total_watts * safety_margin

print()
print("RESULTS")
print("="*60)
print("Panel size needed:", round(panel_w), "W")
print("Panel size with 20% safety:", round(panel_w_safe), "W")
print("Panels needed (550W):", panels_needed, "panels")
print("Battery energy needed:", round(battery_kwh_needed, 2), "kWh")
print("Battery size:", round(battery_ah_needed), "Ah at", battery_voltage, "V")
print("Batteries needed (5.12kWh each):", batteries_needed, "batteries")
print("Inverter size needed:", round(inverter_w), "W -> Use 10kW inverter")