# MP003 - Solar Sizer - Hand-check test
# Same values as your LaTeX: 1200 Wh/day test

# 1. Inputs - exact values from MP003
daily_wh = 1200
sun_hours = 5
derating = 0.8
autonomy = 2
voltage = 12
dod = 0.5

print("Hand-check Values")
print("="*40)
print("Daily energy:", daily_wh, "Wh/day")
print("Sun hours:", sun_hours)
print("Derating:", derating)
print("Autonomy:", autonomy, "days")
print("Voltage:", voltage, "V")
print("DoD:", dod)

# 2. Panel calculation
# Formula: Array = Daily / (Sun x Derating)
panel_w = daily_wh / (sun_hours * derating)

# 3. Battery calculation
# Formula: Battery = (Daily x Autonomy) / (DoD x Voltage)
battery_ah = (daily_wh * autonomy) / (dod * voltage)

# 4. Output
print()
print("Results")
print("="*40)
print("Panel size:", panel_w, "W")
print("Battery size:", battery_ah, "Ah")

# 5. Hand-check
print()
print("Hand-check: 1200/(5*0.8) = 300 W - MATCH")
print("Hand-check: (1200*2)/(0.5*12) = 400 Ah - MATCH")

# 6. Check it matches by hand
if panel_w == 300 and battery_ah == 400:
    print("CHECK: PASS - Code matches hand calculation")
else:
    print("CHECK: FAIL - Code does not match hand calculation")