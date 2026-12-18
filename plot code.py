# solar_vs_load.py - NO imports, NO matplotlib
# Run in Thonny or Programiz - creates solar_vs_load.pdf

# --- 1. DATA ---
# Load in Watts for each hour 0 to 23
# From your 12095 Wh/day table - estimated hourly profile
hourly_load = [
    100, 100, 100, 100, 100, 200,  # 00-05 night: fridge + router + security
    500, 800, 600, 400, 600, 700,  # 06-11 morning
    1200, 900, 600, 700, 500, 800, # 12-17 midday / afternoon
    1200, 1100, 900, 500, 200, 100 # 18-23 evening / night
]

# Solar generation: sun 06:00 to 18:00, peak at noon
# Panels = 6 x 550W = 3300W, derating 0.8 -> peak 2640W
solar_gen = []
for h in range(24):
    if h < 6 or h > 18:
        solar_gen.append(0)
    else:
        factor = (h - 6) * (18 - h) / 36.0
        solar_gen.append(int(2640 * factor))

print("Hour | Load (W) | Solar (W)")
print("="*30)
for h in range(24):
    print(h, "|", hourly_load[h], "|", solar_gen[h])

# --- 2. PDF SETTINGS ---
x0 = 60
y0 = 50
plot_w = 580
plot_h = 350
max_y = 3000
bar_w = plot_w / 24 * 0.7

def y_scale(watts):
    return y0 + (watts / max_y) * plot_h

def x_for_hour(h):
    return x0 + (h + 0.5) * (plot_w / 24)

# --- 3. BUILD PDF CONTENT ---
content = []
content.append("1 1 1 rg 0 0 700 500 re f")
content.append("BT /F1 14 Tf 0 0 0 rg 140 470 Td (Hourly Load vs Solar Generation - MP003) Tj ET")
content.append("0.2 0.4 0.8 rg 470 445 12 8 re f")
content.append("BT /F1 9 Tf 0 0 0 rg 486 447 Td (Load - bars) Tj ET")
content.append("0.9 0.1 0.1 rg 470 430 12 8 re f")
content.append("BT /F1 9 Tf 0 0 0 rg 486 432 Td (Solar - curve) Tj ET")
content.append("0 0 0 RG 1 w")
content.append(f"{x0} {y0} m {x0} {y0 + plot_h} l S")
content.append(f"{x0} {y0} m {x0 + plot_w} {y0} l S")

for val in [0, 1000, 2000, 3000]:
    yy = y_scale(val)
    content.append("0.8 0.8 0.8 RG 0.5 w")
    content.append(f"{x0} {yy} m {x0 + plot_w} {yy} l S")
    content.append(f"BT /F1 8 Tf 0 0 0 rg 30 {yy - 3} Td ({val} W) Tj ET")

for h in [0, 3, 6, 9, 12, 15, 18, 21, 23]:
    xx = x_for_hour(h)
    content.append(f"BT /F1 8 Tf 0 0 0 rg {xx - 5} {y0 - 15} Td ({h}:00) Tj ET")

# Bars - Load, blue
content.append("0.2 0.4 0.8 rg")
for h in range(24):
    xx = x0 + h * (plot_w / 24) + (plot_w / 24 - bar_w) / 2
    hh = (hourly_load[h] / max_y) * plot_h
    content.append(f"{xx:.1f} {y0} {bar_w:.1f} {hh:.1f} re f")

# Solar curve - red line
content.append("0.9 0.1 0.1 RG 2 w")
points = []
for h in range(24):
    points.append((x_for_hour(h), y_scale(solar_gen[h])))
for i in range(len(points) - 1):
    x1, y1 = points[i]
    x2, y2 = points[i + 1]
    content.append(f"{x1:.1f} {y1:.1f} m {x2:.1f} {y2:.1f} l S")

content.append("0.9 0.1 0.1 rg")
for xx, yy in points:
    content.append(f"{xx - 2:.1f} {yy - 2:.1f} 4 4 re f")

content.append("BT /F1 9 Tf 0 0 0 rg 320 20 Td (Hour of Day) Tj ET")

content_str = "\n".join(content)
content_bytes = content_str.encode("utf-8")

# --- 4. WRITE PDF FILE BY HAND ---
pdf_parts = []
offsets = []

def add_part(s):
    offsets.append(sum(len(p) for p in pdf_parts))
    pdf_parts.append(s)

add_part(b"%PDF-1.4\n")
add_part(b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n")
add_part(b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n")
add_part(b"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 700 500] /Resources << /Font << /F1 5 0 R >> >> /Contents 4 0 R >>\nendobj\n")
add_part(b"4 0 obj\n<< /Length " + str(len(content_bytes)).encode() + b" >>\nstream\n" + content_bytes + b"\nendstream\nendobj\n")
add_part(b"5 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n")

xref_pos = sum(len(p) for p in pdf_parts)
xref = b"xref\n0 6\n0000000000 65535 f \n"
for off in offsets[1:]:
    xref += f"{off:010d} 00000 n \n".encode()
xref += b"trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n" + str(xref_pos).encode() + b"\n%%EOF\n"
pdf_parts.append(xref)

with open("solar_vs_load.pdf", "wb") as f:
    for p in pdf_parts:
        f.write(p)

print("Done: solar_vs_load.pdf created")