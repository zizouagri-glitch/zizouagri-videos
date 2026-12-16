import cairocffi as cairo, math, subprocess, sys, os, random
from collections import namedtuple
Ext=namedtuple('Ext','x_bearing y_bearing width height x_advance y_advance')
_te=cairo.Context.text_extents
cairo.Context.text_extents=lambda self,s: Ext(*_te(self,s))

W, H, FPS = 1080, 1920, 30
CREAM = (0.965, 0.941, 0.875)
DG = (0.14, 0.31, 0.16)
G = (0.24, 0.49, 0.23)
LG = (0.55, 0.73, 0.36)
BR = (0.48, 0.31, 0.18)
DBR = (0.33, 0.21, 0.12)
SOIL = (0.40, 0.26, 0.15)
Y = (0.91, 0.73, 0.19)
RED = (0.78, 0.27, 0.18)
BLUE = (0.36, 0.62, 0.80)
WHITE = (1, 1, 1)
FONT = "Montserrat"

def clamp(x, a=0, b=1): return max(a, min(b, x))
def prog(t, a, b): return clamp((t - a) / (b - a))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def back(x):
    x = clamp(x); c = 1.7
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

def rr(c, x, y, w, h, r):
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    c.close_path()

def font(c, size, bold=True):
    c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size)

def text_c(c, s, cx, y, size, col, alpha=1, bold=True):
    font(c, size, bold)
    e = c.text_extents(s)
    c.set_source_rgba(*col, alpha)
    c.move_to(cx - e.width / 2 - e.x_bearing, y)
    c.show_text(s)

def wrap(c, s, size, maxw, bold=True):
    font(c, size, bold)
    words, lines, cur = s.split(' '), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if c.text_extents(t).x_advance > maxw and cur:
            lines.append(cur); cur = w_
        else: cur = t
    lines.append(cur)
    return lines

def para(c, s, cx, y, size, col, alpha=1, bold=True, maxw=900, lh=1.22):
    for i, l in enumerate(wrap(c, s, size, maxw, bold)):
        text_c(c, l, cx, y + i * size * lh, size, col, alpha, bold)

def appear(t, a, d=0.45):
    p = ease(prog(t, a, a + d)); return p, (1 - p) * 40

def bg(c):
    c.set_source_rgb(*CREAM); c.paint()
    # soft hills at bottom
    for i, (col, yb, amp) in enumerate([(LG, 1720, 40), (G, 1790, 30)]):
        c.set_source_rgba(*col, 0.35 + 0.25 * i)
        c.move_to(0, H); c.line_to(0, yb)
        for x in range(0, W + 1, 20):
            c.line_to(x, yb - amp * math.sin(x / 260 + i * 2))
        c.line_to(W, H); c.close_path(); c.fill()

def header(c, t, step, title):
    p, dy = appear(t, 0.0, 0.4)
    c.save(); c.translate(0, -dy)
    font(c, 36)
    label = "ÉCHANTILLONNER SON SOL"
    e = c.text_extents(label)
    w = e.x_advance + 70
    rr(c, (W - w) / 2, 150, w, 74, 37); c.set_source_rgba(*DG, p); c.fill()
    text_c(c, label, W / 2, 200, 36, CREAM, p)
    if step:
        rr(c, W / 2 - 75, 250, 150, 64, 32); c.set_source_rgba(*Y, p); c.fill()
        text_c(c, f"{step}/4", W / 2, 295, 38, DG, p)
    c.restore()

def caption(c, t, a, big, small=None):
    p, dy = appear(t, a, 0.5)
    c.save(); c.translate(0, dy)
    rr(c, 60, 1230, W - 120, 370, 40)
    c.set_source_rgba(1, 1, 1, 0.92 * p); c.fill()
    para(c, big, W / 2, 1335, 66, DG, p, maxw=880)
    if small:
        p2, _ = appear(t, a + 0.6, 0.5)
        n = len(wrap(c, big, 66, 880))
        para(c, small, W / 2, 1335 + n * 80 + 20, 44, BR, p2, bold=False, maxw=880, lh=1.25)
    c.restore()

def fade(c, t, dur, fin=0.25, fout=0.3):
    a = max(1 - prog(t, 0, fin) if fin > 0 else 0, prog(t, dur - fout, dur))
    if a > 0:
        c.set_source_rgba(*CREAM, a); c.paint()

# ---------- illustrations ----------
def field(c, x, y, w, h, p=1):
    rr(c, x, y, w, h, 30); c.set_source_rgba(*SOIL, p); c.fill()
    c.save(); rr(c, x, y, w, h, 30); c.clip()
    for i in range(0, int(w) + 60, 60):
        c.set_source_rgba(*LG, 0.55 * p)
        c.rectangle(x + i + 10, y, 22, h); c.fill()
    c.restore()

def bag(c, cx, cy, s, p, label=None):
    c.save(); c.translate(cx, cy); c.scale(s, s)
    c.move_to(-110, -120); c.line_to(110, -120); c.line_to(130, 150); c.line_to(-130, 150); c.close_path()
    c.set_source_rgba(0.93, 0.89, 0.80, p); c.fill_preserve()
    c.set_line_width(8); c.set_source_rgba(*BR, p); c.stroke()
    c.move_to(-110, -120); c.line_to(-90, -160); c.line_to(90, -160); c.line_to(110, -120)
    c.stroke()
    rr(c, -80, -40, 160, 110, 14); c.set_source_rgba(1, 1, 1, p); c.fill()
    if label:
        text_c(c, label, 0, 30, 48, DG, p)
    c.restore()

def cross(c, cx, cy, s, p):
    if p <= 0: return
    c.save(); c.translate(cx, cy); c.scale(back(p), back(p))
    c.arc(0, 0, 52 * s, 0, 2 * math.pi); c.set_source_rgb(*RED); c.fill()
    c.set_source_rgb(1, 1, 1); c.set_line_width(14 * s); c.set_line_cap(cairo.LINE_CAP_ROUND)
    d = 22 * s
    c.move_to(-d, -d); c.line_to(d, d); c.move_to(d, -d); c.line_to(-d, d); c.stroke()
    c.restore()

def check(c, cx, cy, s, p):
    if p <= 0: return
    c.save(); c.translate(cx, cy); c.scale(back(p), back(p))
    c.arc(0, 0, 60 * s, 0, 2 * math.pi); c.set_source_rgb(*G); c.fill()
    c.set_source_rgb(1, 1, 1); c.set_line_width(15 * s); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.move_to(-26 * s, 2 * s); c.line_to(-6 * s, 22 * s); c.line_to(28 * s, -18 * s); c.stroke()
    c.restore()

def sprout(c, cx, cy, g):
    # stem
    hgt = 260 * ease(g)
    c.set_source_rgb(*G); c.set_line_width(18); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(cx, cy); c.curve_to(cx - 10, cy - hgt * 0.4, cx + 10, cy - hgt * 0.7, cx, cy - hgt); c.stroke()
    for side, at, sz in [(-1, 0.55, 1.0), (1, 0.8, 1.15)]:
        lp = ease(prog(g, at - 0.25, at + 0.2))
        if lp <= 0: continue
        bx, by = cx, cy - hgt * at
        c.save(); c.translate(bx, by); c.rotate(side * -0.5); c.scale(side * lp * sz, lp * sz)
        c.move_to(0, 0); c.curve_to(40, -60, 120, -60, 150, 0); c.curve_to(120, 40, 40, 40, 0, 0)
        c.set_source_rgb(*LG); c.fill_preserve(); c.set_source_rgb(*G); c.set_line_width(5); c.stroke()
        c.restore()

# ---------- scenes ----------
def s_hook(c, t, D):
    bg(c)
    header(c, t, None, "")
    p, dy = appear(t, 0.05, 0.4)
    bag(c, W / 2, 560 + dy, 1.15 * back(prog(t, 0.05, 0.5)) if t > 0.05 else 0.01, p, "400 g")
    p1, d1 = appear(t, 0.35, 0.4)
    text_c(c, "Ce petit sac de terre…", W / 2, 860 + d1, 60, DG, p1)
    p2, d2 = appear(t, 1.1, 0.4)
    text_c(c, "représente jusqu'à", W / 2, 960 + d2, 56, BR, p2, bold=False)
    n = int(20000 * ease(prog(t, 1.3, 2.4)))
    p3, d3 = appear(t, 1.3, 0.3)
    s = f"{n:,}".replace(",", " ")
    text_c(c, s, W / 2, 1120 + d3, 150, G, p3)
    text_c(c, "tonnes de sol !", W / 2, 1220 + d3, 72, DG, p3)
    p4, d4 = appear(t, 2.9, 0.5)
    rr(c, 90, 1330 + d4, W - 180, 230, 40); c.set_source_rgba(*DG, p4); c.fill()
    para(c, "Voici comment bien le prélever.", W / 2, 1425 + d4, 60, CREAM, p4, maxw=820)
    text_c(c, "(10 ha de champ, sur 15 cm d'épaisseur)", W / 2, 1640, 34, BR, prog(t, 2.4, 2.8), bold=False)

def zig_pts(x, y, w, h, n=20):
    # W-shaped zigzag across the field
    verts = [(x + 60, y + 60), (x + w * 0.28, y + h - 60), (x + w * 0.5, y + 80),
             (x + w * 0.72, y + h - 60), (x + w - 60, y + 60)]
    segs = [(verts[i], verts[i + 1]) for i in range(len(verts) - 1)]
    lens = [math.dist(a, b) for a, b in segs]; L = sum(lens)
    pts = []
    for k in range(n):
        d = L * k / (n - 1); acc = 0
        for (a, b), l in zip(segs, lens):
            if d <= acc + l + 1e-6:
                f = (d - acc) / l; pts.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)); break
            acc += l
    return verts, lens, L, pts

def s_zigzag(c, t, D):
    bg(c); header(c, t, 1, "")
    x, y, w, h = 90, 400, 900, 640
    fp = ease(prog(t, 0.1, 0.6))
    c.save(); c.translate(W / 2, y + h / 2); c.scale(0.9 + 0.1 * fp, 0.9 + 0.1 * fp); c.translate(-W / 2, -(y + h / 2))
    field(c, x, y, w, h, fp)
    verts, lens, L, pts = zig_pts(x, y, w, h)
    dp = ease(prog(t, 0.8, 4.2)) * L
    c.set_source_rgb(*Y); c.set_line_width(10); c.set_dash([28, 18]); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(*verts[0]); acc = 0
    for i, l in enumerate(lens):
        a, b = verts[i], verts[i + 1]
        if dp >= acc + l: c.line_to(*b)
        else:
            f = max(0, (dp - acc) / l); c.line_to(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f); break
        acc += l
    if dp > 0: c.stroke()
    c.new_path(); c.set_dash([])
    count = 0
    for k, (px, py) in enumerate(pts):
        when = 0.8 + 3.4 * k / (len(pts) - 1)
        q = prog(t, when, when + 0.25)
        if q > 0:
            count += 1
            r = 16 * back(q)
            c.arc(px, py, r + 5, 0, 2 * math.pi); c.set_source_rgb(1, 1, 1); c.fill()
            c.arc(px, py, r, 0, 2 * math.pi); c.set_source_rgb(*DBR); c.fill()
    c.restore()
    # counter badge
    bp, bd = appear(t, 0.6, 0.4)
    rr(c, W / 2 - 200, 1075 + bd, 400, 120, 60); c.set_source_rgba(*DG, bp); c.fill()
    text_c(c, f"{count} carottes", W / 2, 1155 + bd, 58, CREAM, bp)
    caption(c, t, 0.4, "Marche en zigzag", "Au moins 20 carottes, sur 10 ha maximum par échantillon")

def s_depth(c, t, D):
    bg(c); header(c, t, 2, "")
    x0, top, bot = 150, 560, 1160
    sp = ease(prog(t, 0.1, 0.6))
    c.save(); c.translate(0, (1 - sp) * 60)
    # soil layers
    layers = [(top, top + 220, (0.36, 0.23, 0.13)), (top + 220, top + 420, (0.47, 0.32, 0.18)), (top + 420, bot, (0.60, 0.44, 0.27))]
    for a, b, col in layers:
        c.rectangle(x0, a, 820, b - a); c.set_source_rgba(*col, sp); c.fill()
    random.seed(3)
    for _ in range(70):
        c.arc(x0 + random.random() * 820, top + 30 + random.random() * (bot - top - 40), 4 + random.random() * 6, 0, 2 * math.pi)
        c.set_source_rgba(0.25, 0.16, 0.09, 0.5 * sp); c.fill()
    # grass
    c.rectangle(x0, top - 30, 820, 34); c.set_source_rgba(*G, sp); c.fill()
    for i in range(0, 820, 26):
        c.move_to(x0 + i, top - 28); c.line_to(x0 + i + 10, top - 62 - (i * 7 % 20)); c.line_to(x0 + i + 20, top - 28)
        c.set_source_rgba(*LG, sp); c.fill()
    # 15 cm band  (scale: 15 cm -> 220 px, 30 cm -> 440)
    bandp = ease(prog(t, 2.4, 2.9))
    c.rectangle(x0 + 6, top + 4, 808, 216); c.set_source_rgba(*Y, 0.22 * bandp); c.fill()
    c.rectangle(x0 + 6, top + 4, 808, 216); c.set_source_rgba(*Y, bandp); c.set_line_width(8); c.set_dash([20, 12]); c.stroke(); c.set_dash([])
    # ruler
    rx = 70
    c.rectangle(rx, top, 60, 470); c.set_source_rgba(1, 1, 1, sp); c.fill()
    for cm in range(0, 31, 5):
        yy = top + cm * 220 / 15
        c.move_to(rx + 60, yy); c.line_to(rx + (20 if cm % 15 == 0 else 38), yy)
        c.set_source_rgba(*DG, sp); c.set_line_width(4); c.stroke()
    font(c, 30)
    for cm in (0, 15, 30):
        c.set_source_rgba(*DG, sp); c.move_to(rx + 66 if False else rx - 2, top + cm * 220 / 15 - 10)
    # probe
    dp = ease(prog(t, 0.8, 2.3))
    py = top - 330 + 330 * dp + 220 * dp
    px = 560
    c.set_source_rgb(0.55, 0.57, 0.6); c.rectangle(px - 22, py - 330, 44, 330); c.fill()
    c.set_source_rgb(0.35, 0.37, 0.4); rr(c, px - 120, py - 360, 240, 46, 20); c.fill()
    c.set_source_rgb(0.75, 0.77, 0.8); c.rectangle(px - 22, py - 330, 12, 330); c.fill()
    c.restore()
    # big label
    lp, ld = appear(t, 2.5, 0.45)
    rr(c, 640, 620 + ld, 330, 130, 30); c.set_source_rgba(*DG, lp); c.fill()
    text_c(c, "15 cm", 805, 710 + ld, 76, Y, lp)
    lp2, ld2 = appear(t, 3.6, 0.45)
    c.move_to(x0, top + 440); c.line_to(x0 + 820, top + 440)
    c.set_source_rgba(1, 1, 1, 0.8 * lp2); c.set_line_width(5); c.set_dash([14, 10]); c.stroke(); c.set_dash([])
    text_c(c, "30 cm : test de nitrates", 640, top + 430 + ld2 - 18, 38, WHITE, lp2)
    caption(c, t, 0.4, "Prélève sur 15 cm de profondeur", "Toujours à la même profondeur pour chaque carotte")

def s_avoid(c, t, D):
    bg(c); header(c, t, 3, "")
    x, y, w, h = 90, 400, 900, 700
    fp = ease(prog(t, 0.1, 0.6))
    field(c, x, y, w, h, fp)
    # border strip
    c.save(); rr(c, x, y, w, h, 30); c.clip()
    c.set_source_rgba(0.85, 0.80, 0.55, 0.75 * fp); c.set_line_width(70); rr(c, x, y, w, h, 30); c.stroke()
    c.restore()
    # wet spot
    c.save(); c.translate(x + 260, y + 470); c.scale(1.4, 0.9)
    c.arc(0, 0, 90, 0, 2 * math.pi); c.set_source_rgba(*BLUE, 0.85 * fp); c.fill(); c.restore()
    # manure pile
    mx, my = x + 650, y + 260
    c.move_to(mx - 120, my + 50); c.curve_to(mx - 80, my - 70, mx + 80, my - 70, mx + 120, my + 50); c.close_path()
    c.set_source_rgba(0.29, 0.18, 0.09, fp); c.fill()
    # labels + crosses
    items = [(x + 120, y + 70, "Bordures", 1.0), (x + 260, y + 470, "Zone mouillée", 1.9), (mx, my - 20, "Tas de fumier", 2.8)]
    for cx, cy, lab, a in items:
        q = prog(t, a, a + 0.35)
        cross(c, cx, cy, 1.0, q)
        lp = ease(prog(t, a + 0.15, a + 0.5))
        font(c, 36); e = c.text_extents(lab)
        rr(c, cx - e.x_advance / 2 - 22, cy + 66, e.x_advance + 44, 60, 30); c.set_source_rgba(1, 1, 1, 0.95 * lp); c.fill()
        text_c(c, lab, cx, cy + 108, 36, RED, lp)
    check(c, x + 640, y + 520, 1.2, prog(t, 3.8, 4.2))
    caption(c, t, 0.4, "Évite les zones à part", "Échantillonne-les séparément si elles sont grandes")

def bucket(c, cx, cy, p):
    c.move_to(cx - 190, cy - 170); c.line_to(cx + 190, cy - 170); c.line_to(cx + 150, cy + 190); c.line_to(cx - 150, cy + 190); c.close_path()
    c.set_source_rgba(0.95, 0.95, 0.93, p); c.fill_preserve(); c.set_source_rgba(*G, p); c.set_line_width(10); c.stroke()
    c.move_to(cx - 190, cy - 170); c.line_to(cx + 190, cy - 170); c.set_line_width(22); c.stroke()
    c.arc_negative(cx, cy - 170, 190, 0, math.pi); c.set_line_width(6); c.set_source_rgba(0.5, 0.5, 0.5, p); c.stroke()
    text_c(c, "PLASTIQUE", cx, cy - 60, 42, G, p)

def s_bucket(c, t, D):
    bg(c); header(c, t, 4, "")
    cx, cy = 400, 830
    bp = ease(prog(t, 0.1, 0.5))
    # soil inside (fills)
    fill = ease(prog(t, 0.6, 2.6))
    # falling cores
    random.seed(5)
    for k in range(8):
        a = 0.5 + k * 0.25
        q = prog(t, a, a + 0.5)
        if 0 < q < 1:
            ox = cx - 90 + random.random() * 180
            yy = 380 + q * q * 430
            rr(c, ox - 18, yy - 55, 36, 110, 16); c.set_source_rgb(*DBR); c.fill()
        else:
            random.random()
    bucket(c, cx, cy, bp)
    if fill > 0:
        c.save()
        c.move_to(cx - 175, cy - 150); c.line_to(cx + 175, cy - 150); c.line_to(cx + 150, cy + 185); c.line_to(cx - 150, cy + 185); c.close_path(); c.clip()
        top = cy + 185 - 150 * fill
        c.rectangle(cx - 200, top, 400, 400); c.set_source_rgba(*SOIL, 0.9); c.fill()
        c.restore()
        bucket_text_p = bp
        text_c(c, "PLASTIQUE", cx, cy - 60, 42, G, bucket_text_p)
    # stir arrow
    sp = prog(t, 2.7, 3.6)
    if sp > 0:
        ang = sp * 2 * math.pi * 1.5
        c.save(); c.translate(cx, cy + 110)
        c.set_source_rgba(*Y, min(1, sp * 4) * (1 - prog(t, 3.7, 4.0))); c.set_line_width(14); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.arc(0, 0, 60, ang, ang + 4.5); c.stroke()
        ex, ey = 60 * math.cos(ang + 4.5), 60 * math.sin(ang + 4.5)
        c.arc(ex, ey, 16, 0, 2 * math.pi); c.fill()
        c.restore()
        text_c(c, "Mélange bien !", cx, 400, 50, DG, min(1, sp * 4))
    # no metal
    mp, md = appear(t, 1.0, 0.4)
    c.save(); c.translate(820, 560 + md)
    c.move_to(-80, -70); c.line_to(80, -70); c.line_to(60, 80); c.line_to(-60, 80); c.close_path()
    c.set_source_rgba(0.62, 0.65, 0.68, mp); c.fill()
    text_c(c, "MÉTAL", 0, 20, 32, WHITE, mp)
    c.restore()
    cross(c, 880, 500 + md, 0.8, prog(t, 1.3, 1.6))
    # bag to lab
    gp = prog(t, 3.7, 4.2)
    if gp > 0:
        c.move_to(cx + 200, 900); c.line_to(690, 900)
        c.set_source_rgba(*DG, gp); c.set_line_width(10); c.stroke()
        c.move_to(715, 900); c.line_to(680, 875); c.line_to(680, 925); c.close_path(); c.fill()
        bag(c, 830, 930, 0.95 * back(gp), 1, "400 g")
        text_c(c, "au labo", 830, 1130, 44, DG, ease(gp))
    caption(c, t, 0.4, "Mélange dans un seau en plastique", "Pas de métal ! Puis envoie environ 400 g au labo")

def s_cta(c, t, D):
    bg(c)
    # soil mound
    c.move_to(240, 1000); c.curve_to(360, 900, 720, 900, 840, 1000); c.close_path()
    c.set_source_rgb(*SOIL); c.fill()
    sprout(c, W / 2, 940, prog(t, 0.2, 2.0))
    p, d = appear(t, 0.5, 0.5)
    text_c(c, "Un bon échantillon,", W / 2, 360 + d, 64, BR, p, bold=False)
    text_c(c, "un bon engrais !", W / 2, 450 + d, 74, DG, p)
    p2, d2 = appear(t, 1.6, 0.5)
    sc = 1 + 0.04 * math.sin(max(0, t - 2.2) * 5)
    c.save(); c.translate(W / 2, 1230 + d2); c.scale(sc, sc)
    rr(c, -400, -110, 800, 220, 60); c.set_source_rgba(*G, p2); c.fill()
    text_c(c, "Abonne-toi", 0, 0, 84, CREAM, p2)
    text_c(c, "pour une astuce agricole", 0, 62, 40, CREAM, p2, bold=False)
    c.restore()
    text_c(c, "chaque jour", W / 2, 1420 + d2, 60, DG, p2)
    text_c(c, "Source : ministère de l'Agriculture de l'Ontario", W / 2, 1560, 30, BR, prog(t, 2.2, 2.6), bold=False)

SCENES = [("s1", s_hook, 4.5), ("s2", s_zigzag, 8.0), ("s3", s_depth, 7.5),
          ("s4", s_avoid, 7.0), ("s5", s_bucket, 7.5), ("s6", s_cta, 5.5)]

def draw(fn, t, D):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    c = cairo.Context(surf)
    fn(c, t, D)
    fade(c, t, D, fin=0.0 if fn is s_hook else 0.25)
    return surf

def render_scene(name, fn, D, out):
    tmp = out + ".part.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                          "-pix_fmt", "yuv420p", "-r", str(FPS), tmp], stdin=subprocess.PIPE)
    n = int(round(D * FPS))
    for i in range(n):
        s = draw(fn, i / FPS, D)
        p.stdin.write(bytes(s.get_data()))
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, out)

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "still":
        for name, fn, D in SCENES:
            for tt in [float(x) for x in sys.argv[2:]] or [D - 0.5]:
                draw(fn, min(tt, D - 0.35), D).write_to_png(f"/home/claude/video/still_{name}_{tt}.png")
    else:
        names = sys.argv[2:] or [s[0] for s in SCENES]
        for name, fn, D in SCENES:
            if name in names:
                render_scene(name, fn, D, f"/home/claude/video/{name}.mp4")
