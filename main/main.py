from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math

W, H = 800, 480
img = Image.new('RGB', (W, H), (5, 5, 10))
draw = ImageDraw.Draw(img)

def polar(cx, cy, r, angle_deg):
    a = math.radians(angle_deg)
    return (cx + r * math.cos(a), cy + r * math.sin(a))

def draw_arc_thick(d, cx, cy, r, a_start, a_end, color, width=8, steps=400):
    pts = []
    for i in range(steps + 1):
        t = a_start + (a_end - a_start) * i / steps
        a = math.radians(t)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    for i in range(len(pts) - 1):
        d.line([pts[i], pts[i+1]], fill=color, width=width)

def radial_line(d, cx, cy, r1, r2, angle_deg, color, width=2):
    a = math.radians(angle_deg)
    p1 = (cx + r1 * math.cos(a), cy + r1 * math.sin(a))
    p2 = (cx + r2 * math.cos(a), cy + r2 * math.sin(a))
    d.line([p1, p2], fill=color, width=width)

def font(size, bold=False):
    name = "LiberationSans-Bold.ttf" if bold else "LiberationSans-Regular.ttf"
    try:
        return ImageFont.truetype(f"/usr/share/fonts/truetype/liberation/{name}", size)
    except:
        return ImageFont.load_default()

def draw_text_center(d, x, y, text, fnt, color):
    bb = d.textbbox((0,0), text, font=fnt)
    tw, th = bb[2]-bb[0], bb[3]-bb[1]
    d.text((x - tw/2, y - th/2), text, fill=color, font=fnt)

# Background gradient
for y in range(H):
    v = int(7 + (14 - 7) * (1 - y / H))
    draw.line([(0, y), (W, y)], fill=(v, v, v + 5))

# Main bezel
draw.rounded_rectangle([6, 6, W-6, H-6], radius=22,
                        fill=(12, 12, 20), outline=(30, 30, 48), width=2)

A_S, A_E = 135, 405

# ============================================================
# GAUGE FUNCTION
# ============================================================
def draw_gauge(d, cx, cy, r, a_start, a_end, labels, n_sub,
               ring_color=(35, 120, 255), red_zone=False):
    draw_arc_thick(d, cx, cy, r - 6, a_start, a_end, ring_color, width=9)
    if red_zone:
        n = len(labels) - 1
        red_s = a_start + (a_end - a_start) * (n - 1.5) / n
        draw_arc_thick(d, cx, cy, r - 6, red_s, a_end, (210, 35, 0), width=9)
    draw_arc_thick(d, cx, cy, r - 15, a_start, a_end, (18, 50, 105), width=2)
    fr = r - 17
    d.ellipse([cx-fr, cy-fr, cx+fr, cy+fr], fill=(9, 9, 16))
    d.ellipse([cx-fr, cy-fr, cx+fr, cy+fr], outline=(22, 22, 38), width=1)
    for i in range(n_sub + 1):
        ang = a_start + (a_end - a_start) * i / n_sub
        radial_line(d, cx, cy, fr - 11, fr - 5, ang, (60, 60, 90), 1)
    f_lbl = font(10, bold=True)
    n_lbl = len(labels)
    for i, lbl in enumerate(labels):
        ang = a_start + (a_end - a_start) * i / (n_lbl - 1)
        radial_line(d, cx, cy, fr - 13, fr - 4, ang, (155, 155, 192), 2)
        lx2, ly2 = polar(cx, cy, fr - 25, ang)
        draw_text_center(d, lx2, ly2, lbl, f_lbl, (180, 180, 205))
    return fr

# ============================================================
# SIDE BATTERY PANEL FUNCTION
# panel_rect: [x1,y1,x2,y2]  gauge_cx: gauge center x (for circle overlap side)
# ============================================================
def draw_temp_panel(d, img, px1, py1, px2, py2, current_temp=78, lx=195, ly=242, lr=148, side='left'):
    pw  = px2 - px1
    pcx = (px1 + px2) // 2

    # Wedge: full height on outer edge, tapers toward circle on inner edge
    py_mid   = (py1 + py2) // 2
    tr_top_y = py1 + int((py_mid - py1) * 0.28)
    tr_bot_y = py2 - int((py2 - py_mid) * 0.28)

    if side == 'left':
        trap = [(px1, py1), (px2, tr_top_y), (px2, tr_bot_y), (px1, py2)]
    else:  # right — mirrored: full height on right, tapers left
        trap = [(px2, py1), (px1, tr_top_y), (px1, tr_bot_y), (px2, py2)]

    # Fill
    d.polygon(trap, fill=(10, 10, 20))
    # Outline
    d.polygon(trap, outline=(35, 55, 100), width=2)

    scale_top    = py1 + 80
    scale_bottom = py2 - 80
    scale_h      = scale_bottom - scale_top
    temp_min, temp_max = 50, 130

    def temp_to_y(t):
        # 130 at top, 50 at bottom
        return int(scale_top + (temp_max - t) / (temp_max - temp_min) * scale_h)

    if side == 'left':
        tick_x1_major = px1 + 2
        tick_x1_minor = px1 + 2
        tick_x2       = px1 + 14
        lbl_x         = px1 + 4
        therm_x       = px1 + 4
    else:
        tick_x1_major = px2 - 2
        tick_x1_minor = px2 - 2
        tick_x2       = px2 - 14
        lbl_x         = px2 - 22
        therm_x       = px2 - 18

    # Only draw content for left panel; right panel is empty (shape only)
    if side == 'right':
        return

    # Major labels — horizontal: 130 top, 90 middle, 50 bottom
    f_lbl = font(9, bold=True)
    suffix = '°'
    d.text((lbl_x, scale_top - 2),                          f'130{suffix}', fill=(210, 35, 35),   font=f_lbl)
    d.text((lbl_x, (scale_top + scale_bottom)//2 - 6),      f'90{suffix}',  fill=(180, 180, 200), font=f_lbl)
    d.text((lbl_x, scale_bottom - 12),                       f'50{suffix}',  fill=(180, 180, 200), font=f_lbl)

    # Thermometer icon — left-aligned at bottom
    fy = py2 - 38
    tx = px1 + 12
    ty = fy
    d.rounded_rectangle([tx-3, ty-18, tx+3, ty+4], radius=3,
                          fill=(210,35,35), outline=(255,80,80), width=1)
    d.ellipse([tx-7, ty, tx+7, ty+14], fill=(210,35,35), outline=(255,80,80), width=1)
    d.line([(tx, ty-14), (tx, ty+2)], fill=(255,120,120), width=2)

    # 2 minor ticks between 50-90 and 90-130
    for seg_min, seg_max in [(50, 90), (90, 130)]:
        for i in (1, 2):
            t  = seg_min + (seg_max - seg_min) * i / 3
            ty = temp_to_y(t)
            col = (200, 150, 50) if seg_min == 90 else (140, 140, 170)
            d.line([(tick_x1_minor, ty), (tick_x2, ty)], fill=col, width=1)







# ============================================================
# LAYOUT
# ============================================================
# Side panel dimensions
PW = 78    # panel width
PH = 366   # panel height
PY1 = (H - PH) // 2  # vertically centered
PY2 = PY1 + PH

# Gauges — shifted inward a bit to allow overlap effect
LX, LY, LR = 195, 242, 148
RX, RY, RR = 605, 242, 148

# Left battery panel (rectangle left of gauge, circle overlaps from right)
LP_X1 = 12
LP_X2 = LP_X1 + PW   # ~94
draw_temp_panel(draw, img, LP_X1, PY1, LP_X2, PY2, current_temp=78)

# Right battery panel (rectangle right of gauge, circle overlaps from left)
RP_X2 = W - 12
RP_X1 = RP_X2 - PW   # ~706
draw_temp_panel(draw, img, RP_X1, PY1, RP_X2, PY2, current_temp=78, side='right')

# ============================================================
# LEFT GAUGE (RPM) — drawn over panel so circle overlaps
# ============================================================
fr_l = draw_gauge(draw, LX, LY, LR, A_S, A_E,
                  ['1','2','3','4','5','6','7','8'], 40,
                  ring_color=(35, 125, 255), red_zone=True)

draw_text_center(draw, LX - 4, LY - 6, 'P', font(68, bold=True), (235, 235, 255))


# RPM needle
na = math.radians(A_S + 5)
nx, ny = LX + math.cos(na)*(fr_l-32), LY + math.sin(na)*(fr_l-32)
draw.line([(LX, LY), (nx, ny)], fill=(255,255,255), width=3)
draw.ellipse([LX-8, LY-8, LX+8, LY+8], fill=(35,35,50))
draw.ellipse([LX-4, LY-4, LX+4, LY+4], fill=(155,155,175))

# Temp labels
draw.text((LX-LR+4, LY-28), '90', fill=(110,110,140), font=font(9))
draw.text((LX-LR+4, LY+14), '50', fill=(110,110,140), font=font(9))
draw.text((LX-LR+4, LY-48), '°C', fill=(110,110,140), font=font(9))

# Bottom gauge icons


# ============================================================
# RIGHT GAUGE (Speed)
# ============================================================
spd_lbls = ['20','40','60','80','100','120','140','160','180']
fr_r = draw_gauge(draw, RX, RY, RR, A_S, A_E,
                  spd_lbls, 36, ring_color=(35, 125, 255))

draw_text_center(draw, RX, RY - 10, '0', font(68, bold=True), (235, 235, 255))
draw_text_center(draw, RX, RY + 38, 'km/h', font(14, bold=True), (140,140,168))

# Speed needle
sa = math.radians(A_S + 3)
sx, sy = RX + math.cos(sa)*(fr_r-32), RY + math.sin(sa)*(fr_r-32)
draw.line([(RX, RY), (sx, sy)], fill=(255,255,255), width=3)
draw.ellipse([RX-8, RY-8, RX+8, RY+8], fill=(35,35,50))
draw.ellipse([RX-4, RY-4, RX+4, RY+4], fill=(155,155,175))

# Fuel labels


# Red brake indicator
rb_x, rb_y = RX + 44, RY + 100
draw.ellipse([rb_x-12, rb_y-12, rb_x+12, rb_y+12], fill=(170,18,0))
draw.text((rb_x-3, rb_y-8), '!', fill=(255,255,255), font=font(13, bold=True))

# ============================================================
# CENTER DISPLAY
# ============================================================
CX  = 400
CX1, CX2 = 350, 450
CY1, CY2 = 18, 458

draw.rounded_rectangle([CX1, CY1, CX2, CY2], radius=10,
                        fill=(6, 6, 14), outline=(22, 22, 38), width=1)

# Top bar
draw.line([(CX1+4, 84), (CX2-4, 84)], fill=(20,20,35), width=1)

draw.text((W - 90, 12), '10:08', fill=(255, 255, 255), font=font(16, bold=True))




# Road area
draw.rectangle([CX1+6, 86, CX2-6, 400], fill=(7,7,18))
road_pts = [(CX1+46, 398), (CX2-46, 398), (CX+40, 148), (CX-40, 148)]
draw.polygon(road_pts, fill=(18,18,34))
draw.line([(CX1+46, 398), (CX-40, 148)], fill=(35,72,162), width=3)
draw.line([(CX2-46, 398), (CX+40, 148)], fill=(35,72,162), width=3)
for i in range(6):
    t1 = 0.07 + i * 0.14
    t2 = t1 + 0.07
    if t2 > 1: break
    y1 = int(398 + (148-398)*t1)
    y2 = int(398 + (148-398)*t2)
    draw.line([(CX, y1), (CX, y2)], fill=(80,80,110), width=2)

# Car icon
car_cx, car_cy = CX, 300
draw.rounded_rectangle([car_cx-24, car_cy-16, car_cx+24, car_cy+20], radius=4, fill=(190,190,212))
draw.rounded_rectangle([car_cx-17, car_cy-33, car_cx+17, car_cy-12], radius=5, fill=(165,165,184))
draw.rounded_rectangle([car_cx-14, car_cy-30, car_cx+14, car_cy-14], radius=3, fill=(20,36,66))
draw.ellipse([car_cx-22, car_cy-8,  car_cx-12, car_cy+2], fill=(255,182,50))
draw.ellipse([car_cx+12, car_cy-8,  car_cx+22, car_cy+2], fill=(255,182,50))
draw.rounded_rectangle([car_cx-11, car_cy+6, car_cx+11, car_cy+14], radius=2, fill=(42,42,62))



# Odometer
draw.line([(CX1+6, 408), (CX2-6, 408)], fill=(18,18,32), width=1)






# ============================================================
# İZOLASYON UYARISI — merkez panelin üstü (saat altı)
# ============================================================
iso_x, iso_y = CX, 65
draw.polygon([(iso_x, iso_y-16), (iso_x+15, iso_y+8), (iso_x-15, iso_y+8)],
             outline=(255,200,0), fill=(30,25,0), width=2)
draw_text_center(draw, iso_x, iso_y+1, '!', font(12, bold=True), (255,200,0))
draw_text_center(draw, iso_x, iso_y+20, 'İZO', font(7), (255,200,0))

# ============================================================
# KÖR NOKTA UYARISI — İZO altında → APEX
apex_y = iso_y + 36
draw_text_center(draw, CX, apex_y + 12, 'APEX', font(16, bold=True), (255, 255, 255))
# ============================================================


# ============================================================
# TRAFİK LEVHALARI — merkez dikdörtgenin sol ve sağ yanı
# ============================================================
sign_r = 28

# Sol yan — 30 hız sınırı
s30_cx = CX1 - sign_r - 4
s30_cy = CY1 + sign_r + 10
draw.ellipse([s30_cx-sign_r, s30_cy-sign_r, s30_cx+sign_r, s30_cy+sign_r],
             fill=(255,255,255), outline=(210,30,30), width=4)
draw_text_center(draw, s30_cx, s30_cy+2, '30', font(22, bold=True), (10,10,10))

# Sağ yan — STOP
stp_cx = CX2 + sign_r + 4
stp_cy = CY1 + sign_r + 10
draw.ellipse([stp_cx-sign_r, stp_cy-sign_r, stp_cx+sign_r, stp_cy+sign_r],
             fill=(210,30,30))
draw_text_center(draw, stp_cx, stp_cy+2, 'STOP', font(13, bold=True), (255,255,255))
draw.ellipse([LX-LR-4, LY-LR-4, LX+LR+4, LY+LR+4], outline=(16,26,48), width=3)
draw.ellipse([RX-RR-4, RY-RR-4, RX+RR+4, RY+RR+4], outline=(16,26,48), width=3)


# ============================================================
# BATTERY INFO — below gauge circles
# Left circle: SoC + Batarya Gerilimi
# Right circle: Batarya Akımı + Batarya Sıcaklığı
# ============================================================
bat_y1 = LY + LR + 10   # just below circle bottom
bat_y2 = bat_y1 + 22

# Left circle: Bat. Sıc. | Güç | Gerilim — yan yana
def draw_bat_item(d, cx, y, label, value, unit, col):
    f_lbl = font(8)
    f_val = font(10, bold=True)
    draw_text_center(d, cx, y,      label,             f_lbl, (255, 255, 255))
    draw_text_center(d, cx, y + 14, f'{value} {unit}', f_val,  col)

draw_bat_item(draw, LX - 38, bat_y1, 'Bat. Sıc.', '28.3', '°C', (255, 255, 255))
draw_bat_item(draw, LX + 38, bat_y1, 'Güç',       '24.5', 'kW', (255, 255, 255))

# Below LEFT gauge
draw_text_center(draw, LX, bat_y1 + 7, '·', font(14), (60, 60, 90))

# Below RIGHT gauge


draw_text_center(draw, RX, bat_y1 + 7, '·', font(14), (60, 60, 90))

# ============================================================
# GLOW
# ============================================================
glow = Image.new('RGBA', (W,H), (0,0,0,0))
gd   = ImageDraw.Draw(glow)
draw_arc_thick(gd, LX, LY, LR-6, A_S, A_E, (25,75,195,65), width=18)
draw_arc_thick(gd, RX, RY, RR-6, A_S, A_E, (25,75,195,65), width=18)
glow = glow.filter(ImageFilter.GaussianBlur(radius=9))

img_rgba = img.convert('RGBA')
img_rgba = Image.alpha_composite(img_rgba, glow)
img_final = img_rgba.convert('RGB')
img_final.save(r'C:\Users\LENOVO\Desktop\dashboard_temp.jpg', 'JPEG', quality=95)

print('Saved: dashboard_temp.jpg  800x480')