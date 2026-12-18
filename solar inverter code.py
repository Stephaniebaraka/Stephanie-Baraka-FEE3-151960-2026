#!/usr/bin/env python3
"""
SOLAR HOME SIZER  (standalone - needs only Python)
=========================================================================
The house loads and design parameters are set at the top of the script.
Run:   python solar_home_sizer.py

Calculation order:
  1. Daily energy need            (Wh/day, + safety margin)
  2. Panel wattage                (with the system derating factor)
  3. Battery capacity             (Ah at the system voltage)
  4. Inverter rating              (from the largest simultaneous load)
  5. Pick parts from the catalogue and report costs
"""
import math

# ----------------------------------------------------------------------------
# DESIGN PARAMETERS
# ----------------------------------------------------------------------------
PEAK_SUN_HOURS = 5.3        # hours/day
SYSTEM_VOLTAGE = 240        # volts
DEPTH_OF_DISCHARGE = 0.80   # lithium battery
DAYS_OF_AUTONOMY = 2        # days without sun
INVERTER_EFFICIENCY = 0.90  # pure sine wave; 0.92 rated, 0.90 "to be safe"
BATTERY_EFFICIENCY = 0.95
SAFETY_MARGIN = 0.20        # future loads and battery ageing
DERATING_FACTOR = 1.25      # multiply by 1.25 (same as dividing by 0.80)

# ----------------------------------------------------------------------------
# APPLIANCES
#   power_w : total running watts of the row (all units together)
#   hours   : hours of use per day
#   surge_w : worst-case starting watts of the row (all units together)
# ----------------------------------------------------------------------------
APPLIANCES = [
    # name,              qty, power_w, hours, surge_w
    ("fridge",             1,    75.0,  24.0, 1200),
    ("television set",     1,    65.0,   8.0,  135),
    ("microwave",          1,   700.0,   3.0, 1400),
    ("wifi router",        1,     9.0,  24.0,   12),
    ("iron box",           1,  1100.0,   1.0, 1200),
    ("smart tv box",       1,    10.0,   3.0,   12),
    ("washing machine",    1,   440.0,   1.5, 1760),
    ("dispenser",          1,   122.5,   5.0,  450),
    ("DStv decoder",       1,    19.0,   5.0,   20),
    ("fryer",              1,  1900.0,   1.5, 1900),
    ("piano",              1,     1.5,   0.5,   50),
    ("hand mixer",         1,   260.0,  0.45,  780),
    ("toaster",            1,   750.0,  0.45,  800),
    ("blender",            1,   300.0,   0.5,  900),
    ("sandwich maker",     1,   700.0,   0.5,  700),
    ("water pump",         1,   550.0,  0.75, 2200),
    ("stereo",             2,   350.0,   1.0,  600),   # 2 units
    ("chargers",           7,   262.5,   1.5,  455),   # 7 units
    ("bulbs",             20,   190.0,   6.0,  200),   # 20 units
    ("security lights",    2,    40.0,  12.0,   60),   # 2 units
]

# Appliances assumed to run at the same moment (None = all, the worst case).
# Example: ["fridge", "wifi router", "bulbs", "microwave"]
SIMULTANEOUS_LOADS = None

# ----------------------------------------------------------------------------
# PARTS CATALOGUE  (while these lists are empty, sizing runs but no parts are priced)
#   panel   : {"name": ..., "watts": ...,          "price": ...}
#   battery : {"name": ..., "ah": ..., "volts": ..., "price": ...}
#   inverter: {"name": ..., "watts": ..., "surge_watts": ... (optional), "price": ...}
# ----------------------------------------------------------------------------
PANELS = []
BATTERIES = []
INVERTERS = []


# ----------------------------------------------------------------------------
# 1-4  SIZING
# ----------------------------------------------------------------------------
def size_system():
    res = {}

    # 1. DAILY ENERGY NEED
    load_wh = sum(p * h for _, _, p, h, _ in APPLIANCES)
    design_wh = load_wh * (1 + SAFETY_MARGIN)
    dc_wh = design_wh / (INVERTER_EFFICIENCY * BATTERY_EFFICIENCY)
    res.update(load_wh=load_wh, design_wh=design_wh, dc_wh=dc_wh)

    # 2. PANEL WATTAGE (with derating factor)
    res["panel_w"] = dc_wh / PEAK_SUN_HOURS * DERATING_FACTOR

    # 3. BATTERY CAPACITY (Ah)
    res["battery_wh"] = dc_wh * DAYS_OF_AUTONOMY / DEPTH_OF_DISCHARGE
    res["battery_ah"] = res["battery_wh"] / SYSTEM_VOLTAGE

    # 4. INVERTER RATING from the largest simultaneous load
    names = {n.lower() for n in SIMULTANEOUS_LOADS} if SIMULTANEOUS_LOADS else None
    group = [a for a in APPLIANCES if names is None or a[0].lower() in names]
    running_w = sum(a[2] for a in group)
    # one start-up at a time: add the biggest extra starting power
    extra = max((max(a[4], a[2]) - a[2] for a in group), default=0.0)
    res.update(running_w=running_w, peak_w=running_w + extra,
               inverter_w=running_w * (1 + SAFETY_MARGIN))
    return res


# ----------------------------------------------------------------------------
# 5  PARTS AND COST
# ----------------------------------------------------------------------------
def pick_parts(res):
    picks = {"panel": None, "battery": None, "inverter": None}

    for m in PANELS:
        n = math.ceil(res["panel_w"] / m["watts"])
        cost = n * m["price"]
        if picks["panel"] is None or (cost, n) < (picks["panel"]["cost"], picks["panel"]["qty"]):
            picks["panel"] = {"item": m, "qty": n, "cost": cost,
                              "note": f"{n * m['watts']:g} W installed"}

    for m in BATTERIES:
        series = math.ceil(SYSTEM_VOLTAGE / m["volts"])
        parallel = math.ceil(res["battery_ah"] / m["ah"])
        n = series * parallel
        cost = n * m["price"]
        if picks["battery"] is None or (cost, n) < (picks["battery"]["cost"], picks["battery"]["qty"]):
            picks["battery"] = {"item": m, "qty": n, "cost": cost,
                                "note": f"{series} series x {parallel} parallel = "
                                        f"{parallel * m['ah']:g} Ah at {series * m['volts']:g} V"}

    for m in INVERTERS:
        if m["watts"] < res["inverter_w"]:
            continue
        if m.get("surge_watts") and m["surge_watts"] < res["peak_w"]:
            continue
        if picks["inverter"] is None or m["price"] < picks["inverter"]["cost"]:
            picks["inverter"] = {"item": m, "qty": 1, "cost": m["price"],
                                 "note": f"{m['watts']:g} W continuous"}
    return picks


# ----------------------------------------------------------------------------
# REPORT
# ----------------------------------------------------------------------------
def main():
    res = size_system()
    line = "=" * 66
    print(line, "\nSOLAR HOME SIZER\n" + line)

    print("\n1. DAILY ENERGY NEED")
    print(f"   Appliance total               : {res['load_wh']:,.1f} Wh/day")
    print(f"   + {SAFETY_MARGIN:.0%} safety margin           : {res['design_wh']:,.1f} Wh/day")
    print(f"   / (inverter eff x battery eff): {res['dc_wh']:,.1f} Wh/day on the DC side")

    print("\n2. PANEL WATTAGE")
    print(f"   {res['dc_wh']:,.1f} / {PEAK_SUN_HOURS} h x {DERATING_FACTOR}"
          f" = {res['panel_w']:,.0f} W")

    print("\n3. BATTERY CAPACITY")
    print(f"   {res['dc_wh']:,.1f} Wh x {DAYS_OF_AUTONOMY} days / {DEPTH_OF_DISCHARGE}"
          f" = {res['battery_wh']:,.0f} Wh")
    print(f"   / {SYSTEM_VOLTAGE} V = {res['battery_ah']:,.1f} Ah")

    print("\n4. INVERTER RATING")
    scope = "all appliances" if SIMULTANEOUS_LOADS is None else ", ".join(SIMULTANEOUS_LOADS)
    print(f"   Simultaneous load ({scope}): {res['running_w']:,.1f} W running")
    print(f"   Peak incl. largest start-up  : {res['peak_w']:,.1f} W")
    print(f"   Inverter = running x (1 + {SAFETY_MARGIN}) = {res['inverter_w']:,.0f} W")

    #!/usr/bin/env python3
"""
SOLAR HOME SIZER  (standalone - needs only Python)
=========================================================================
The house loads and design parameters are set at the top of the script.
Run:   python solar_home_sizer.py

Calculation order:
  1. Daily energy need            (Wh/day, + safety margin)
  2. Panel wattage                (with the system derating factor)
  3. Battery capacity             (Ah at the system voltage)
  4. Inverter rating              (from the largest simultaneous load)
  5. Pick parts from the catalogue and report costs
"""
import math

# ----------------------------------------------------------------------------
# DESIGN PARAMETERS
# ----------------------------------------------------------------------------
PEAK_SUN_HOURS = 5.3        # hours/day
SYSTEM_VOLTAGE = 240        # volts
DEPTH_OF_DISCHARGE = 0.80   # lithium battery
DAYS_OF_AUTONOMY = 2        # days without sun
INVERTER_EFFICIENCY = 0.90  # pure sine wave; 0.92 rated, 0.90 "to be safe"
BATTERY_EFFICIENCY = 0.95
SAFETY_MARGIN = 0.20        # future loads and battery ageing
DERATING_FACTOR = 1.25      # multiply by 1.25 (same as dividing by 0.80)

# ----------------------------------------------------------------------------
# APPLIANCES
#   power_w : total running watts of the row (all units together)
#   hours   : hours of use per day
#   surge_w : worst-case starting watts of the row (all units together)
# ----------------------------------------------------------------------------
APPLIANCES = [
    # name,              qty, power_w, hours, surge_w
    ("fridge",             1,    75.0,  24.0, 1200),
    ("television set",     1,    65.0,   8.0,  135),
    ("microwave",          1,   700.0,   3.0, 1400),
    ("wifi router",        1,     9.0,  24.0,   12),
    ("iron box",           1,  1100.0,   1.0, 1200),
    ("smart tv box",       1,    10.0,   3.0,   12),
    ("washing machine",    1,   440.0,   1.5, 1760),
    ("dispenser",          1,   122.5,   5.0,  450),
    ("DStv decoder",       1,    19.0,   5.0,   20),
    ("fryer",              1,  1900.0,   1.5, 1900),
    ("piano",              1,     1.5,   0.5,   50),
    ("hand mixer",         1,   260.0,  0.45,  780),
    ("toaster",            1,   750.0,  0.45,  800),
    ("blender",            1,   300.0,   0.5,  900),
    ("sandwich maker",     1,   700.0,   0.5,  700),
    ("water pump",         1,   550.0,  0.75, 2200),
    ("stereo",             2,   350.0,   1.0,  600),   # 2 units
    ("chargers",           7,   262.5,   1.5,  455),   # 7 units
    ("bulbs",             20,   190.0,   6.0,  200),   # 20 units
    ("security lights",    2,    40.0,  12.0,   60),   # 2 units
]

# Appliances assumed to run at the same moment (None = all, the worst case).
# Example: ["fridge", "wifi router", "bulbs", "microwave"]
SIMULTANEOUS_LOADS = None

# ----------------------------------------------------------------------------
# PARTS CATALOGUE  (while these lists are empty, sizing runs but no parts are priced)
#   panel   : {"name": ..., "watts": ...,          "price": ...}
#   battery : {"name": ..., "ah": ..., "volts": ..., "price": ...}
#   inverter: {"name": ..., "watts": ..., "surge_watts": ... (optional), "price": ...}
# ----------------------------------------------------------------------------
PANELS = []
BATTERIES = []
INVERTERS = []


# ----------------------------------------------------------------------------
# 1-4  SIZING
# ----------------------------------------------------------------------------
def size_system():
    res = {}

    # 1. DAILY ENERGY NEED
    load_wh = sum(p * h for _, _, p, h, _ in APPLIANCES)
    design_wh = load_wh * (1 + SAFETY_MARGIN)
    dc_wh = design_wh / (INVERTER_EFFICIENCY * BATTERY_EFFICIENCY)
    res.update(load_wh=load_wh, design_wh=design_wh, dc_wh=dc_wh)

    # 2. PANEL WATTAGE (with derating factor)
    res["panel_w"] = dc_wh / PEAK_SUN_HOURS * DERATING_FACTOR

    # 3. BATTERY CAPACITY (Ah)
    res["battery_wh"] = dc_wh * DAYS_OF_AUTONOMY / DEPTH_OF_DISCHARGE
    res["battery_ah"] = res["battery_wh"] / SYSTEM_VOLTAGE

    # 4. INVERTER RATING from the largest simultaneous load
    names = {n.lower() for n in SIMULTANEOUS_LOADS} if SIMULTANEOUS_LOADS else None
    group = [a for a in APPLIANCES if names is None or a[0].lower() in names]
    running_w = sum(a[2] for a in group)
    # one start-up at a time: add the biggest extra starting power
    extra = max((max(a[4], a[2]) - a[2] for a in group), default=0.0)
    res.update(running_w=running_w, peak_w=running_w + extra,
               inverter_w=running_w * (1 + SAFETY_MARGIN))
    return res


# ----------------------------------------------------------------------------
# 5  PARTS AND COST
# ----------------------------------------------------------------------------
def pick_parts(res):
    picks = {"panel": None, "battery": None, "inverter": None}

    for m in PANELS:
        n = math.ceil(res["panel_w"] / m["watts"])
        cost = n * m["price"]
        if picks["panel"] is None or (cost, n) < (picks["panel"]["cost"], picks["panel"]["qty"]):
            picks["panel"] = {"item": m, "qty": n, "cost": cost,
                              "note": f"{n * m['watts']:g} W installed"}

    for m in BATTERIES:
        series = math.ceil(SYSTEM_VOLTAGE / m["volts"])
        parallel = math.ceil(res["battery_ah"] / m["ah"])
        n = series * parallel
        cost = n * m["price"]
        if picks["battery"] is None or (cost, n) < (picks["battery"]["cost"], picks["battery"]["qty"]):
            picks["battery"] = {"item": m, "qty": n, "cost": cost,
                                "note": f"{series} series x {parallel} parallel = "
                                        f"{parallel * m['ah']:g} Ah at {series * m['volts']:g} V"}

    for m in INVERTERS:
        if m["watts"] < res["inverter_w"]:
            continue
        if m.get("surge_watts") and m["surge_watts"] < res["peak_w"]:
            continue
        if picks["inverter"] is None or m["price"] < picks["inverter"]["cost"]:
            picks["inverter"] = {"item": m, "qty": 1, "cost": m["price"],
                                 "note": f"{m['watts']:g} W continuous"}
    return picks


# ----------------------------------------------------------------------------
# REPORT
# ----------------------------------------------------------------------------
def main():
    res = size_system()
    line = "=" * 66
    print(line, "\nSOLAR HOME SIZER\n" + line)

    print("\n1. DAILY ENERGY NEED")
    print(f"   Appliance total               : {res['load_wh']:,.1f} Wh/day")
    print(f"   + {SAFETY_MARGIN:.0%} safety margin           : {res['design_wh']:,.1f} Wh/day")
    print(f"   / (inverter eff x battery eff): {res['dc_wh']:,.1f} Wh/day on the DC side")

    print("\n2. PANEL WATTAGE")
    print(f"   {res['dc_wh']:,.1f} / {PEAK_SUN_HOURS} h x {DERATING_FACTOR}"
          f" = {res['panel_w']:,.0f} W")

    print("\n3. BATTERY CAPACITY")
    print(f"   {res['dc_wh']:,.1f} Wh x {DAYS_OF_AUTONOMY} days / {DEPTH_OF_DISCHARGE}"
          f" = {res['battery_wh']:,.0f} Wh")
    print(f"   / {SYSTEM_VOLTAGE} V = {res['battery_ah']:,.1f} Ah")

    print("\n4. INVERTER RATING")
    scope = "all appliances" if SIMULTANEOUS_LOADS is None else ", ".join(SIMULTANEOUS_LOADS)
    print(f"   Simultaneous load ({scope}): {res['running_w']:,.1f} W running")
    print(f"   Peak incl. largest start-up  : {res['peak_w']:,.1f} W")
    print(f"   Inverter = running x (1 + {SAFETY_MARGIN}) = {res['inverter_w']:,.0f} W")

    print("\n5. PARTS AND COST")
    if not (PANELS or BATTERIES or INVERTERS):
        print("   The catalogue lists (PANELS, BATTERIES, INVERTERS) are empty.")
        print("   Fill them in at the top of this script and re-run to get parts and cost.")
        print("\n" + line)
        return
    picks = pick_parts(res)
    total = 0.0
    for key, label in (("panel", "Panels"), ("battery", "Batteries"), ("inverter", "Inverter")):
        pk = picks[key]
        if pk is None:
            print(f"   {label:<10}: no suitable item in catalogue")
            continue
        print(f"   {label:<10}: {pk['qty']} x {pk['item']['name']} @ {pk['item']['price']:,.2f}"
              f" = {pk['cost']:,.2f}   ({pk['note']})")
        total += pk["cost"]
    print(f"   {'TOTAL':<10}: {total:,.2f}")
    print("\n" + line)


if __name__ == "__main__":
    main()
    # Parts and Costs

parts = [
    {
        "name": "Batteries - Chloride Exide Solar Platinum Lithium 25.6V 200Ah, 5.12kWh",
        "qty": 6,
        "unit_low": 95000,
        "unit_high": 105000
    },
    {
        "name": "Inverter - 10kW 48V Hybrid Pure Sine Wave",
        "qty": 1,
        "unit_low": 150000,
        "unit_high": 180000
    },
    {
        "name": "Solar Panels - 550W Monocrystalline",
        "qty": 6,
        "unit_low": 11000,
        "unit_high": 13750
    },
    {
        "name": "Mounting + Breakers + Cables + Labour",
        "qty": 1,
        "unit_low": 35000,
        "unit_high": 65000
    },
]

print("PARTS AND COSTS")
print("="*70)

total_low = 0
total_high = 0

for p in parts:
    low = p["qty"] * p["unit_low"]
    high = p["qty"] * p["unit_high"]
    mid = (low + high) / 2
    total_low += low
    total_high += high
    print(p["name"])
    print(f"  Qty: {p['qty']} x KES {p['unit_low']:,} - {p['unit_high']:,}")
    print(f"  Total: KES {low:,} - {high:,}  (Mid: KES {mid:,.0f})")
    print()

print("="*70)
print(f"TOTAL LOW:  KES {total_low:,}")
print(f"TOTAL HIGH: KES {total_high:,}")
print(f"TOTAL MID:  KES {(total_low + total_high)/2:,.0f}")
print()

# Simple text bar chart - no matplotlib needed
print("COST BREAKDOWN")
print("="*70)
for p in parts:
    mid = p["qty"] * (p["unit_low"] + p["unit_high"]) / 2
    bar_length = int(mid / 10000)
    bar = "#" * bar_length
    print(f"{p['name'][:30]:30} | {bar} KES {mid:,.0f}")

