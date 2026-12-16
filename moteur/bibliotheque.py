import sys, os, math, random, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render import *  # noqa  # helpers, colours, cairo

_sc = cairo.Context.scale
def _safe_scale(self, sx, sy=None):
    sy = sx if sy is None else sy
    f = lambda v: v if abs(v) > 1e-3 else (1e-3 if v >= 0 else -1e-3)
    _sc(self, f(sx), f(sy))
cairo.Context.scale = _safe_scale
CX, CY = W / 2, 760   # illustration centre

def header2(c, t, label, step):
    p, dy = appear(t, 0.0, 0.4)
    c.save(); c.translate(0, -dy)
    font(c, 36); e = c.text_extents(label); w = e.x_advance + 70
    rr(c, (W - w) / 2, 150, w, 74, 37); c.set_source_rgba(*DG, p); c.fill()
    text_c(c, label, W / 2, 200, 36, CREAM, p)
    if step:
        rr(c, W / 2 - 75, 250, 150, 64, 32); c.set_source_rgba(*Y, p); c.fill()
        text_c(c, f"{step}/4", W / 2, 295, 38, DG, p)
    c.restore()

def pop(c, t, a, cx, cy, d=0.4):
    """start a scaled group around (cx,cy); returns alpha"""
    q = prog(t, a, a + d); s = back(q) if q > 0 else 0.001
    c.save(); c.translate(cx, cy); c.scale(max(s, 0.001), max(s, 0.001)); c.translate(-cx, -cy)
    return min(1, q * 3)

def label(c, s, cx, cy, size=38, col=DG, bgc=WHITE, a=1):
    font(c, size); e = c.text_extents(s)
    rr(c, cx - e.x_advance / 2 - 24, cy - size * 0.95, e.x_advance + 48, size * 1.55, size * 0.77)
    c.set_source_rgba(*bgc, 0.95 * a); c.fill()
    text_c(c, s, cx, cy, size, col, a)

def arrow(c, x1, y1, x2, y2, col=DG, a=1, w=10):
    c.set_source_rgba(*col, a); c.set_line_width(w); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(x1, y1); c.line_to(x2, y2); c.stroke()
    ang = math.atan2(y2 - y1, x2 - x1)
    c.move_to(x2 + 8 * math.cos(ang), y2 + 8 * math.sin(ang))
    c.line_to(x2 - 30 * math.cos(ang - 0.5), y2 - 30 * math.sin(ang - 0.5))
    c.line_to(x2 - 30 * math.cos(ang + 0.5), y2 - 30 * math.sin(ang + 0.5)); c.close_path(); c.fill()

def soil_block(c, x, y, w, h, a=1, grass=True):
    c.rectangle(x, y, w, h); c.set_source_rgba(*SOIL, a); c.fill()
    random.seed(int(x + y))
    for _ in range(int(w * h / 9000)):
        c.arc(x + random.random() * w, y + 20 + random.random() * (h - 30), 3 + random.random() * 5, 0, 2 * math.pi)
        c.set_source_rgba(0.25, 0.16, 0.09, 0.5 * a); c.fill()
    if grass:
        c.rectangle(x, y - 14, w, 18); c.set_source_rgba(*G, a); c.fill()

def drop(c, x, y, s, col=BLUE, a=1):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.move_to(0, -40); c.curve_to(25, -5, 30, 10, 30, 20); c.arc(0, 20, 30, 0, math.pi); c.curve_to(-30, 10, -25, -5, 0, -40)
    c.set_source_rgba(*col, a); c.fill(); c.restore()

def bug(c, x, y, s=1, a=1, col=(0.15, 0.15, 0.15), wing=0):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgba(0.85, 0.92, 1, 0.8 * a)
    for sd in (-1, 1):
        c.save(); c.rotate(sd * (0.5 + 0.3 * math.sin(wing))); c.scale(1, 0.5)
        c.arc(sd * 20, -20, 18, 0, 2 * math.pi); c.restore(); c.fill()
    c.save(); c.scale(0.7, 1); c.arc(0, 0, 18, 0, 2 * math.pi); c.restore()
    c.set_source_rgba(*col, a); c.fill()
    c.arc(0, -20, 9, 0, 2 * math.pi); c.fill()
    c.set_line_width(3)
    for sd in (-1, 1):
        for k in (-8, 2, 12):
            c.move_to(0, k); c.line_to(sd * 22, k + 6); c.stroke()
    c.restore()

def corn(c, x, y, s=1, a=1):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgba(*G, a); c.set_line_width(14); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(0, 0); c.line_to(0, -260); c.stroke()
    for sd, yy in [(-1, -70), (1, -120), (-1, -170), (1, -215)]:
        c.move_to(0, yy); c.curve_to(sd * 60, yy - 40, sd * 100, yy - 20, sd * 120, yy + 20)
        c.set_line_width(12); c.set_source_rgba(*LG, a); c.stroke()
    c.save(); c.translate(18, -150); c.rotate(0.3); c.scale(0.45, 1)
    c.arc(0, 0, 36, 0, 2 * math.pi); c.restore(); c.set_source_rgba(*Y, a); c.fill()
    c.move_to(0, -260); c.line_to(-14, -300); c.move_to(0, -260); c.line_to(14, -300); c.move_to(0, -260); c.line_to(0, -305)
    c.set_source_rgba(*BR, a); c.set_line_width(5); c.stroke()
    c.restore()

def soy(c, x, y, s=1, a=1):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgba(*G, a); c.set_line_width(10); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(0, 0); c.line_to(0, -150); c.stroke()
    for (lx, ly) in [(-60, -90), (60, -110), (-45, -160), (45, -175), (0, -200)]:
        c.move_to(0, ly + 40); c.line_to(lx * 0.6, ly + 10); c.stroke()
        c.save(); c.translate(lx, ly); c.scale(1, 0.7); c.arc(0, 0, 34, 0, 2 * math.pi); c.restore()
        c.set_source_rgba(*LG, a); c.fill(); c.set_source_rgba(*G, a)
    for (px, py) in [(-18, -60), (20, -75)]:
        c.save(); c.translate(px, py); c.rotate(0.4 if px > 0 else -0.4); c.scale(0.35, 1)
        c.arc(0, 0, 26, 0, 2 * math.pi); c.restore(); c.set_source_rgba(0.72, 0.62, 0.30, a); c.fill()
    c.restore()

def wheat(c, x, y, s=1, a=1):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgba(0.78, 0.62, 0.22, a); c.set_line_width(8); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for dx in (-30, 0, 30):
        c.move_to(dx * 0.3, 0); c.line_to(dx, -200); c.stroke()
        for k in range(6):
            for sd in (-1, 1):
                c.save(); c.translate(dx + sd * 9, -205 - k * 17); c.rotate(sd * 0.5); c.scale(0.5, 1)
                c.arc(0, 0, 12, 0, 2 * math.pi); c.restore(); c.set_source_rgba(*Y, a); c.fill()
        c.set_source_rgba(0.78, 0.62, 0.22, a)
    c.restore()

def weed(c, x, y, s=1, a=1):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgba(0.42, 0.55, 0.20, a)
    for ang in (-1.1, -0.5, 0, 0.5, 1.1):
        c.save(); c.rotate(ang); c.scale(0.3, 1); c.arc(0, -45, 45, 0, 2 * math.pi); c.restore(); c.fill()
    c.restore()

def lettuce(c, x, y, s=1, a=1):
    c.save(); c.translate(x, y); c.scale(s, s)
    for r, col in [(95, (0.40, 0.66, 0.28)), (75, (0.55, 0.78, 0.35)), (50, (0.70, 0.86, 0.45))]:
        c.new_path()
        for i in range(0, 361, 6):
            ang = math.radians(i); rr_ = r * (1 + 0.08 * math.sin(i / 18 * math.pi))
            px, py = rr_ * math.cos(ang), -abs(rr_ * math.sin(ang)) * 0.9 if i <= 180 else rr_ * 0.25 * math.sin(ang) * -1
            c.line_to(px, py)
        c.close_path(); c.set_source_rgba(*col, a); c.fill()
    c.restore()

def calendar(c, x, y, s, txt, a=1, sub=None):
    c.save(); c.translate(x, y); c.scale(s, s)
    rr(c, -120, -110, 240, 230, 24); c.set_source_rgba(1, 1, 1, a); c.fill()
    c.rectangle(-120, -110, 240, 60); c.set_source_rgba(*RED, a); c.fill()
    for xx in (-60, 60):
        rr(c, xx - 8, -130, 16, 40, 8); c.set_source_rgba(*DG, a); c.fill()
    text_c(c, txt, 0, 50, 74, DG, a)
    if sub: text_c(c, sub, 0, 100, 30, BR, a, bold=False)
    c.restore()

def thermo(c, x, y, level, a=1, lab=None):
    rr(c, x - 22, y - 260, 44, 260, 22); c.set_source_rgba(1, 1, 1, a); c.fill()
    c.arc(x, y + 20, 42, 0, 2 * math.pi); c.set_source_rgba(*RED, a); c.fill()
    hh = 230 * level
    rr(c, x - 12, y - hh, 24, hh + 10, 12); c.fill()
    if lab: label(c, lab, x + 140, y - hh + 14, 44, RED, WHITE, a)

def phbar(c, x, y, w, ptr, a=1, zone=None):
    stops = [(0, (0.85, 0.20, 0.18)), (0.25, (0.95, 0.55, 0.15)), (0.43, (0.95, 0.85, 0.25)),
             (0.5, (0.35, 0.72, 0.30)), (0.7, (0.25, 0.55, 0.75)), (1, (0.40, 0.25, 0.65))]
    g = cairo.LinearGradient(x, 0, x + w, 0)
    for o, col in stops: g.add_color_stop_rgba(o, *col, a)
    rr(c, x, y, w, 70, 35); c.set_source(g); c.fill()
    for v in (0, 7, 14):
        text_c(c, str(v), x + w * v / 14, y + 125, 40, DG, a)
    if zone:
        z0, z1 = zone
        c.rectangle(x + w * z0 / 14, y - 14, w * (z1 - z0) / 14, 98)
        c.set_source_rgba(*DG, a); c.set_line_width(8); c.stroke()
    if ptr is not None:
        px = x + w * ptr / 14
        c.move_to(px, y - 8); c.line_to(px - 26, y - 56); c.line_to(px + 26, y - 56); c.close_path()
        c.set_source_rgba(*DG, a); c.fill()
        label(c, f"pH {ptr:.1f}".replace(".", ","), px, y - 80, 44, WHITE, DG, a)

def sack(c, x, y, s, txt, a=1, col=(0.93, 0.89, 0.80), tc=DG, size=48):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.move_to(-120, -150); c.line_to(120, -150); c.line_to(140, 170); c.line_to(-140, 170); c.close_path()
    c.set_source_rgba(*col, a); c.fill_preserve(); c.set_source_rgba(*BR, a); c.set_line_width(7); c.stroke()
    for k in range(6):
        c.move_to(-120 + k * 48, -150); c.line_to(-108 + k * 48, -175); c.line_to(-96 + k * 48, -150)
    c.set_source_rgba(*col, a); c.fill()
    text_c(c, txt, 0, 30, size, tc, a)
    c.restore()

def yellow_card(c, x, y, w, h, a=1):
    c.move_to(x, y - h / 2 - 60); c.line_to(x, y - h / 2); c.set_source_rgba(0.4, 0.4, 0.4, a); c.set_line_width(4); c.stroke()
    rr(c, x - w / 2, y - h / 2, w, h, 12); c.set_source_rgba(0.98, 0.85, 0.10, a); c.fill()
    c.set_source_rgba(0.85, 0.70, 0.05, a); c.set_line_width(2)
    for k in range(1, 6):
        c.move_to(x - w / 2, y - h / 2 + k * h / 6); c.line_to(x + w / 2, y - h / 2 + k * h / 6); c.stroke()
    c.move_to(x - w / 2 + 25, y - h / 2 + 20); c.line_to(x - w / 2 + 60, y - h / 2 + 20)
    c.set_source_rgba(1, 1, 1, 0.6 * a); c.set_line_width(8); c.stroke()

def bin_(c, x, y, s, fill=0, dark=False, a=1):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.move_to(-170, -150); c.line_to(170, -150); c.line_to(150, 180); c.line_to(-150, 180); c.close_path()
    c.set_source_rgba(0.30, 0.45, 0.25, a); c.fill()
    if fill > 0:
        c.save(); c.rectangle(-160, 170 - 300 * fill, 320, 300 * fill); c.clip()
        c.move_to(-160, -140); c.line_to(160, -140); c.line_to(142, 170); c.line_to(-142, 170); c.close_path()
        c.set_source_rgba(*((0.22, 0.14, 0.08) if dark else (0.45, 0.35, 0.18)), a); c.fill(); c.restore()
    c.set_source_rgba(0.22, 0.35, 0.18, a)
    for k in range(-2, 3):
        c.rectangle(k * 60 - 4, -130, 8, 290); c.fill()
    rr(c, -185, -175, 370, 36, 14); c.fill()
    c.restore()

def peel(c, x, y, s, kind, a=1, rot=0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    if kind == 0:  # banana peel
        c.set_source_rgba(0.98, 0.82, 0.20, a)
        for ang in (-0.8, 0, 0.8):
            c.save(); c.rotate(ang); c.scale(0.35, 1); c.arc(0, 40, 50, 0, 2 * math.pi); c.restore(); c.fill()
        c.arc(0, -10, 18, 0, 2 * math.pi); c.fill()
    elif kind == 1:  # apple core
        c.set_source_rgba(0.95, 0.90, 0.70, a); c.save(); c.scale(0.55, 1); c.arc(0, 0, 50, 0, 2 * math.pi); c.restore(); c.fill()
        c.set_source_rgba(*RED, a); c.save(); c.scale(1, 0.35); c.arc(0, -130, 45, 0, 2 * math.pi); c.arc(0, 130, 45, 0, 2 * math.pi); c.restore(); c.fill()
    else:  # leaf
        c.save(); c.scale(0.5, 1); c.arc(0, 0, 50, 0, 2 * math.pi); c.restore()
        c.set_source_rgba(0.70, 0.45, 0.18, a); c.fill()
    c.restore()

# ---------------- generic scenes ----------------
EN_COL = (0.10, 0.36, 0.55)

def text_it(c, s, cx, y, size, col, alpha=1):
    c.select_font_face(FONT, cairo.FONT_SLANT_ITALIC, cairo.FONT_WEIGHT_NORMAL); c.set_font_size(size)
    e = c.text_extents(s); c.set_source_rgba(*col, alpha)
    c.move_to(cx - e.width / 2 - e.x_bearing, y); c.show_text(s)

def wrap_it(c, s, size, maxw):
    c.select_font_face(FONT, cairo.FONT_SLANT_ITALIC, cairo.FONT_WEIGHT_NORMAL); c.set_font_size(size)
    lines, cur = [], ""
    for w_ in s.split(" "):
        t_ = (cur + " " + w_).strip()
        if c.text_extents(t_).x_advance > maxw and cur: lines.append(cur); cur = w_
        else: cur = t_
    lines.append(cur); return lines

def caption2(c, t, a, big, small=None, en=None):
    """Bandeau de légende : titre FR, phrase FR, sous-titre anglais (bas fixe à y=1615)."""
    nb = len(wrap(c, big, 64, 880)); hb = nb * 76
    ns = len(wrap(c, small, 42, 880, bold=False)) if small else 0; hs = ns * 52 + (14 if small else 0)
    ne = len(wrap_it(c, en, 38, 860)) if en else 0; he = ne * 46 + (26 if en else 0)
    h = 60 + hb + hs + he; top = 1615 - h
    p, dy = appear(t, a, 0.5)
    c.save(); c.translate(0, dy)
    rr(c, 60, top, W - 120, h, 40); c.set_source_rgba(1, 1, 1, 0.94 * p); c.fill()
    y = top + 30 + 58
    para(c, big, W / 2, y, 64, DG, p, maxw=880, lh=76 / 64); y += hb
    if small:
        p2, _ = appear(t, a + 0.6, 0.5)
        y += 4; para(c, small, W / 2, y, 42, BR, p2, bold=False, maxw=880, lh=52 / 42); y += ns * 52 + 10
    if en:
        p3, _ = appear(t, a + 1.0, 0.5)
        c.move_to(260, y - 30); c.line_to(W - 260, y - 30); c.set_source_rgba(*EN_COL, 0.25 * p3); c.set_line_width(2); c.stroke()
        y += 8
        for i, l in enumerate(wrap_it(c, en, 38, 860)):
            text_it(c, l, W / 2, y + i * 46, 38, EN_COL, p3)
    c.restore()
    return top

def make_hook(lbl, illus, line1, big, line2, banner, en=None):
    def f(c, t, D):
        bg(c); header2(c, t, lbl, None)
        illus(c, t)
        y0 = 1080 if not en else 1050
        p1, d1 = appear(t, 0.3, 0.4)
        text_c(c, line1, W / 2, y0 + d1, 56, BR, p1, bold=False)
        p2, d2 = appear(t, 0.9, 0.35)
        c.save(); para(c, big, W / 2, y0 + 90 + d2, 82, DG, p2, maxw=940); c.restore()
        n = len(wrap(c, big, 82, 940))
        yb = y0 + 90 + (n - 1) * 100
        if line2:
            p3, d3 = appear(t, 1.6, 0.4)
            yb += 100
            text_c(c, line2, W / 2, yb + d3, 52, G, p3)
        p4, d4 = appear(t, 2.8, 0.5)
        nb = len(wrap(c, banner, 58, 840)); ne = len(wrap_it(c, en, 38, 840)) if en else 0
        h = 100 + 71 * nb + (ne * 46 + 16 if en else 0)
        top = 1400 if not en else max(yb + 50, 1400 - (h - 170))
        rr(c, 90, top + d4, W - 180, h, 40); c.set_source_rgba(*DG, p4); c.fill()
        para(c, banner, W / 2, top + 50 + 52 + d4, 58, CREAM, p4, maxw=840)
        if en:
            for i, l in enumerate(wrap_it(c, en, 38, 840)):
                text_it(c, l, W / 2, top + 50 + 52 + nb * 71 + 6 + i * 46 + d4, 38, Y, p4)
    return f

def make_step(lbl, n, illus, big, small, en=None):
    def f(c, t, D):
        bg(c); header2(c, t, lbl, n)
        if en:
            c.save(); c.translate(540, 380); c.scale(0.9, 0.9); c.translate(-540, -380)
        illus(c, t)
        if en: c.restore()
        caption2(c, t, 0.4, big, small, en)
    return f

def make_cta(lbl, l1, l2, en=None):
    def f(c, t, D):
        bg(c)
        c.move_to(240, 1000); c.curve_to(360, 900, 720, 900, 840, 1000); c.close_path()
        c.set_source_rgb(*SOIL); c.fill()
        sprout(c, W / 2, 940, prog(t, 0.2, 2.0))
        p, d = appear(t, 0.5, 0.5)
        text_c(c, l1, W / 2, 360 + d, 62, BR, p, bold=False)
        font(c, 74); sz = min(74, 74 * 940 / c.text_extents(l2).x_advance)
        text_c(c, l2, W / 2, 450 + d, sz, DG, p)
        if en:
            text_it(c, en, W / 2, 525 + d, min(40, 40 * 940 / max(1, (lambda: (c.select_font_face(FONT, cairo.FONT_SLANT_ITALIC, cairo.FONT_WEIGHT_NORMAL), c.set_font_size(40), c.text_extents(en).x_advance)[2])()) ), EN_COL, p)
        p2, d2 = appear(t, 1.6, 0.5)
        sc = 1 + 0.04 * math.sin(max(0, t - 2.2) * 5)
        c.save(); c.translate(W / 2, 1230 + d2); c.scale(sc, sc)
        rr(c, -400, -110, 800, 220, 60); c.set_source_rgba(*G, p2); c.fill()
        text_c(c, "Abonne-toi", 0, 0, 84, CREAM, p2)
        text_c(c, "pour une astuce agricole", 0, 62, 40, CREAM, p2, bold=False)
        c.restore()
        text_c(c, "chaque jour", W / 2, 1420 + d2, 60, DG, p2)
        if en:
            text_it(c, "Follow for a daily farming tip!", W / 2, 1495 + d2, 40, EN_COL, p2)
    return f

def video(lbl, hook, steps, cta, en=None):
    """en : ancien paramètre (ligne anglaise dans les cartes), désormais ignoré.
    L'anglais passe par les sous-titres FR/EN incrustés de voix.py (NARRATION dans le module de la semaine)."""
    en = {}
    sc = [("h", make_hook(lbl, *hook, en=en.get("hook")), 4.5)]
    for i, (ill, big, small) in enumerate(steps):
        e = en["steps"][i] if en.get("steps") else None
        sc.append((f"p{i+1}", make_step(lbl, i + 1, ill, big, small, e), 7.0))
    sc.append(("c", make_cta(lbl, *cta, en=en.get("cta")), 5.0))
    return sc

# ================= 1. ROTATION =================
def r_hook(c, t):
    soil_block(c, 140, 900, 800, 90)
    for i, x in enumerate((260, 420, 580, 740, 900)):
        if x > 900: break
        corn(c, x - 40, 900, 0.95, ease(prog(t, 0.05 + 0.08 * i, 0.4 + 0.08 * i)))
    random.seed(1)
    nb = int(14 * ease(prog(t, 0.8, 3.0)))
    for k in range(14):
        x, y = 180 + random.random() * 720, 450 + random.random() * 420
        if k < nb: bug(c, x, y, 0.9, 1, wing=t * 30 + k)

def r1(c, t):
    a = ease(prog(t, 0.1, 0.5))
    soil_block(c, 100, 1000, 360, 70, a); soil_block(c, 620, 1000, 360, 70, a)
    corn(c, 280, 1000, 1.1, a)
    random.seed(4)
    for k in range(6):
        bug(c, 160 + random.random() * 240, 600 + random.random() * 300, 0.8, a, wing=t * 30 + k)
    label(c, "Année 1 : maïs", 280, 470, 40, DG, WHITE, a)
    pa = ease(prog(t, 1.4, 1.9))
    arrow(c, 470, 760, 600, 760, Y, pa, 14)
    pb = pop(c, t, 1.8, 800, 900); soy(c, 800, 1000, 1.3, pb); c.restore()
    label(c, "Année 2 : soya", 800, 470, 40, DG, WHITE, ease(prog(t, 1.9, 2.3)))
    random.seed(9)
    for k in range(4):
        x, y = 700 + random.random() * 200, 620 + random.random() * 200
        bug(c, x, y, 0.7, pb * (1 - 0.0), wing=t * 30)
        cross(c, x, y, 0.55, prog(t, 2.6 + 0.2 * k, 2.9 + 0.2 * k))

def r2(c, t):
    a = ease(prog(t, 0.1, 0.5))
    soil_block(c, 120, 820, 840, 340, a)
    soy(c, 540, 820, 1.4, a)
    c.set_source_rgba(0.85, 0.75, 0.55, a); c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND)
    roots = [(-120, 220), (-60, 280), (0, 300), (60, 270), (130, 210)]
    g = ease(prog(t, 0.5, 1.6))
    for rx, ry in roots:
        c.move_to(540, 820); c.curve_to(540 + rx * 0.3 * g, 820 + ry * 0.5 * g, 540 + rx * g, 820 + ry * 0.6 * g, 540 + rx * g, 820 + ry * g); c.stroke()
    for k, (rx, ry) in enumerate(roots):
        for f in (0.55, 0.85):
            q = prog(t, 1.8 + 0.12 * k, 2.1 + 0.12 * k)
            if q > 0:
                c.arc(540 + rx * f, 820 + ry * f, 15 * back(q), 0, 2 * math.pi)
                c.set_source_rgba(0.90, 0.50, 0.55, 1); c.fill()
    label(c, "nodosités", 830, 1110, 38, (0.75, 0.30, 0.40), WHITE, ease(prog(t, 2.4, 2.8)))
    # N from air
    for k in range(5):
        q = (t - 2.8 - k * 0.35) % 2.2 / 2.2 if t > 2.8 + k * 0.35 else -1
        if q >= 0:
            x = 230 + k * 150; y = 420 + q * 430
            text_c(c, "N", x, y, 56, BLUE, 1 - q * 0.6)
    label(c, "azote de l'air", 540, 400, 40, WHITE, BLUE, ease(prog(t, 2.7, 3.1)))

def r3(c, t):
    a = ease(prog(t, 0.1, 0.5))
    field(c, 90, 400, 900, 700, a)
    random.seed(12)
    pts = [(160 + random.random() * 760, 470 + random.random() * 560) for _ in range(14)]
    shrink = 1 - 0.85 * ease(prog(t, 2.2, 3.6))
    for k, (x, y) in enumerate(pts):
        g = ease(prog(t, 0.5 + 0.06 * k, 0.9 + 0.06 * k))
        weed(c, x, y, 1.1 * g * shrink, 1)
    label(c, "mauvaises herbes", 540, 1060, 40, RED, WHITE, ease(prog(t, 1.0, 1.4)) * (1 - prog(t, 2.2, 2.5)))
    check(c, 540, 750, 1.4, prog(t, 3.7, 4.1))

def r4(c, t):
    R = 270; cx, cy = 540, 760
    a = ease(prog(t, 0.1, 0.5))
    c.arc(cx, cy, R, 0, 2 * math.pi); c.set_source_rgba(*LG, 0.35 * a); c.set_line_width(30); c.stroke()
    rot = ease(prog(t, 1.0, 5.5)) * 2 * math.pi
    c.set_source_rgba(*Y, a); c.set_line_width(14)
    c.arc(cx, cy, R, -math.pi / 2, -math.pi / 2 + rot); c.stroke()
    items = [("Maïs", corn, 0.55), ("Soya", soy, 0.8), ("Blé", wheat, 0.7)]
    for k, (nm, fn, s) in enumerate(items):
        ang = -math.pi / 2 + k * 2 * math.pi / 3
        x, y = cx + R * math.cos(ang), cy + R * math.sin(ang)
        q = prog(t, 0.3 + 0.3 * k, 0.7 + 0.3 * k)
        c.arc(x, y, 115 * back(q) if q > 0 else 0.1, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, min(1, q * 3)); c.fill()
        fn(c, x, y + 70, s * 0.85, min(1, q * 3))
        label(c, nm, x, y + 160, 42, WHITE, DG, min(1, q * 3))
    text_c(c, "3 ans", cx, cy + 25, 76, DG, ease(prog(t, 1.2, 1.6)))

ROT = video("ROTATION DES CULTURES",
    (r_hook, "Même culture, même champ…", "chaque année ?", "Les ravageurs adorent ça !", "Voici pourquoi il faut alterner."),
    [(r1, "Casse le cycle des ravageurs", "Ravageurs et maladies perdent leur plante préférée"),
     (r2, "Les légumineuses ajoutent de l'azote", "Soya, pois et trèfle captent l'azote de l'air grâce à leurs racines"),
     (r3, "Moins de mauvaises herbes", "Changer de culture perturbe leur cycle"),
     (r4, "Exemple : maïs, soya, blé", "Une rotation de 3 ans courante en Ontario")],
    ("Change de culture,", "garde ton sol en santé !"),
    en={'hook': 'Same crop, same field, every year? Pests love it!', 'steps': ['Break the pest and disease cycle', 'Legumes add nitrogen from the air', 'Fewer weeds: changing crops disrupts them', 'Example: corn, soybeans, wheat over 3 years'], 'cta': 'Rotate your crops, keep your soil healthy!'})

# ================= 2. HYDROPONIE =================
def tank(c, x, y, w, h, a=1, raft=True, roots=1.0, dots_t=None):
    rr(c, x, y, w, h, 20); c.set_source_rgba(0.80, 0.90, 0.95, a); c.fill()
    c.rectangle(x + 10, y + 50, w - 20, h - 60); c.set_source_rgba(*BLUE, 0.75 * a); c.fill()
    if raft:
        c.rectangle(x - 10, y + 30, w + 20, 40); c.set_source_rgba(0.95, 0.95, 0.95, a); c.fill()
    if dots_t is not None:
        random.seed(2)
        for k in range(26):
            px = x + 30 + random.random() * (w - 60)
            py = y + 90 + ((random.random() * (h - 120) + dots_t * 25 * (1 + k % 3)) % (h - 120))
            c.arc(px, py, 6, 0, 2 * math.pi)
            c.set_source_rgba(*((0.95, 0.85, 0.3) if k % 3 == 0 else (1, 1, 1)), 0.85 * a); c.fill()

def lroots(c, x, y, L, a=1):
    c.set_source_rgba(0.97, 0.95, 0.85, a); c.set_line_width(5)
    for dx in (-30, -12, 6, 24):
        c.move_to(x, y); c.curve_to(x + dx, y + L * 0.3, x + dx * 1.6, y + L * 0.6, x + dx * 1.2, y + L); c.stroke()

def h_hook(c, t):
    q = pop(c, t, 0.1, 540, 700)
    lroots(c, 540, 700, 260 * ease(prog(t, 0.4, 1.2)))
    lettuce(c, 540, 710, 2.0, 1); c.restore()
    sb = ease(prog(t, 1.4, 1.8))
    sack(c, 860, 660, 0.55, "TERRE", sb, size=40)
    cross(c, 860, 640, 1.2, prog(t, 1.6, 2.0))

def h1(c, t):
    a = ease(prog(t, 0.1, 0.5))
    tank(c, 140, 640, 800, 480, a, dots_t=t)
    for k, x in enumerate((300, 540, 780)):
        g = ease(prog(t, 0.4 + 0.15 * k, 1.0 + 0.15 * k))
        lroots(c, x, 690, 300 * g, a)
        lettuce(c, x, 680, 1.15, a)
    label(c, "solution nutritive", 540, 1080, 40, WHITE, (0.20, 0.45, 0.65), ease(prog(t, 1.6, 2.0)))
    label(c, "eau + engrais dissous", 540, 520, 40, DG, WHITE, ease(prog(t, 2.2, 2.6)))

def h2(c, t):
    a = ease(prog(t, 0.1, 0.5))
    # channel
    rr(c, 120, 560, 840, 90, 30); c.set_source_rgba(1, 1, 1, a); c.fill()
    for x in (260, 450, 640, 830):
        lettuce(c, x, 570, 0.8, a)
    # reservoir
    tank(c, 300, 900, 480, 230, a, raft=False, dots_t=t)
    # pump
    rr(c, 820, 960, 120, 120, 20); c.set_source_rgba(0.4, 0.42, 0.45, a); c.fill()
    text_c(c, "pompe", 880, 1180, 36, DG, a)
    # pipe loop
    path = [(880, 960), (880, 700), (960, 700), (960, 605), (120, 605), (90, 605), (90, 1000), (300, 1000)]
    c.set_source_rgba(0.55, 0.57, 0.6, a); c.set_line_width(22); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.move_to(*path[0])
    for p_ in path[1:]: c.line_to(*p_)
    c.stroke()
    # moving dots
    segs = list(zip(path[:-1], path[1:])); lens = [math.dist(p, q) for p, q in segs]; L = sum(lens)
    on = prog(t, 1.0, 1.3)
    for k in range(14):
        d = ((t * 220) + k * L / 14) % L; acc = 0
        for (p, q), l in zip(segs, lens):
            if d <= acc + l:
                f = (d - acc) / l; x, y = p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f; break
            acc += l
        c.arc(x, y, 8, 0, 2 * math.pi); c.set_source_rgba(*BLUE, on); c.fill()
    label(c, "eau + nutriments + oxygène", 540, 820, 40, DG, WHITE, ease(prog(t, 2.0, 2.4)))

def meter(c, x, y, title, val, a=1):
    rr(c, x - 150, y - 210, 300, 420, 40); c.set_source_rgba(*DG, a); c.fill()
    rr(c, x - 115, y - 160, 230, 150, 20); c.set_source_rgba(0.80, 0.92, 0.75, a); c.fill()
    text_c(c, val, x, y - 55, 70, DG, a)
    text_c(c, title, x, y + 80, 52, CREAM, a)
    c.rectangle(x - 18, y + 210, 36, 140); c.set_source_rgba(0.55, 0.57, 0.6, a); c.fill()

def h3(c, t):
    q1 = pop(c, t, 0.2, 320, 760)
    v = 4.0 + 1.9 * ease(prog(t, 0.6, 2.0))
    meter(c, 320, 720, "pH", f"{v:.1f}".replace(".", ","), 1); c.restore()
    q2 = pop(c, t, 0.6, 760, 760)
    e = 0.2 + 1.2 * ease(prog(t, 1.0, 2.4))
    meter(c, 760, 720, "EC", f"{e:.1f}".replace(".", ","), 1); c.restore()
    label(c, "idéal : 5,5 à 6,5", 320, 1150, 40, WHITE, G, ease(prog(t, 2.3, 2.7)))
    label(c, "= dose d'engrais", 760, 1150, 40, WHITE, G, ease(prog(t, 2.8, 3.2)))

def h4(c, t):
    wk = 1 + int(5 * ease(prog(t, 0.6, 3.6)))
    calendar(c, 290, 760, 1.25, f"S{wk}", ease(prog(t, 0.1, 0.5)), "semaine")
    g = 0.35 + 0.95 * ease(prog(t, 0.6, 3.6))
    lettuce(c, 760, 860, 1.6 * g, ease(prog(t, 0.2, 0.6)))
    check(c, 860, 600, 1.0, prog(t, 3.8, 4.2))

HYD = video("LAITUE EN HYDROPONIE",
    (h_hook, "De la laitue fraîche…", "sans terre ?!", "Oui, avec l'hydroponie.", "Voici comment ça marche."),
    [(h1, "Les racines baignent dans l'eau", "Une eau qui contient tous les nutriments dissous"),
     (h2, "Une pompe fait circuler l'eau", "Les racines reçoivent eau, nutriments et oxygène"),
     (h3, "Surveille le pH et l'EC", "pH autour de 5,5 à 6,5 ; l'EC indique la quantité d'engrais"),
     (h4, "Récolte en 4 à 6 semaines", "Après la transplantation, selon la variété")],
    ("Pas de terre,", "mais plein de saveur !"),
    en={'hook': 'Fresh lettuce without soil? Yes, with hydroponics!', 'steps': ['Roots grow in water with dissolved nutrients', 'A pump moves water, nutrients and oxygen', 'Check pH (5.5 to 6.5) and EC (fertilizer level)', 'Harvest 4 to 6 weeks after transplanting'], 'cta': 'No soil, full of flavour!'})

# ================= 3. pH =================
def p_hook(c, t):
    sack(c, 360, 600, 0.9, "ENGRAIS", ease(prog(t, 0.05, 0.4)), size=44)
    soil_block(c, 140, 840, 800, 140)
    random.seed(7)
    for k in range(16):
        st = 0.5 + k * 0.08; q = prog(t, st, st + 0.6)
        if q > 0:
            x = 440 + k * 22 + random.random() * 30; y = 740 + q * 160
            c.arc(x, y, 9, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, 1); c.fill()
    lp = ease(prog(t, 1.8, 2.2))
    if lp > 0:
        for x in (520, 700, 860):
            c.save(); c.translate(x, 920); c.scale(lp, lp)
            rr(c, -28, -10, 56, 46, 8); c.set_source_rgb(*Y); c.fill()
            c.arc(0, -10, 20, math.pi, 2 * math.pi); c.set_line_width(9); c.set_source_rgb(*Y); c.stroke()
            c.restore()

def p1(c, t):
    a = ease(prog(t, 0.1, 0.5))
    v = 14 * (0.5 + 0.45 * math.sin(max(0, t - 0.8) * 1.3 - math.pi / 2) * ease(prog(t, 0.8, 1.2))) if t > 0.8 else 7
    phbar(c, 110, 720, 860, v, a)
    pa = ease(prog(t, 1.2, 1.6))
    text_c(c, "acide", 230, 1000, 46, RED, pa)
    text_c(c, "neutre", 540, 1000, 46, G, pa)
    text_c(c, "basique", 850, 1000, 46, (0.40, 0.25, 0.65), pa)

def p2(c, t):
    a = ease(prog(t, 0.1, 0.5))
    v = 4.5 + 2.0 * ease(prog(t, 0.8, 2.2))
    phbar(c, 110, 940, 860, v, a, zone=(6, 7) if t > 2.2 else None)
    g = prog(t, 0.2, 2.6)
    soil_block(c, 340, 760, 400, 60, a)
    sprout(c, 540, 750, g)
    label(c, "nutriments disponibles", 540, 1180, 40, WHITE, G, ease(prog(t, 2.5, 2.9)))

def p3(c, t):
    a = ease(prog(t, 0.1, 0.5))
    sack(c, 300, 600, 0.7, "CHAUX", a, col=(0.96, 0.96, 0.94), size=40)
    soil_block(c, 140, 760, 800, 90, a)
    random.seed(3)
    for k in range(22):
        st = 0.6 + k * 0.05; q = prog(t, st, st + 0.5)
        if q > 0:
            x = 360 + k * 22 + random.random() * 20; y = 660 + q * 110
            c.arc(x, y, 7, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, 1); c.fill()
    v = 5.0 + 1.5 * ease(prog(t, 1.8, 3.6))
    phbar(c, 110, 990, 860, v, a)

def p4(c, t):
    q = pop(c, t, 0.1, 330, 760); bag(c, 330, 760, 1.0, 1, "pH ?"); c.restore()
    q = pop(c, t, 0.8, 770, 760); calendar(c, 770, 760, 1.3, "3 ans", 1, "environ"); c.restore()
    arrow(c, 480, 760, 610, 760, Y, ease(prog(t, 1.2, 1.6)), 14)

PH = video("LE pH DU SOL",
    (p_hook, "Ton engrais peut être", "gaspillé…", "à cause du pH du sol !", "Voici pourquoi."),
    [(p1, "Le pH mesure l'acidité du sol", "Sous 7 : acide. 7 : neutre. Au-dessus de 7 : basique"),
     (p2, "La plupart des cultures aiment 6 à 7", "C'est là que les nutriments sont le plus disponibles"),
     (p3, "Sol trop acide ? Ajoute de la chaux", "La chaux agricole fait remonter le pH"),
     (p4, "Mesure-le avec une analyse de sol", "Environ tous les 3 ans, au même endroit")],
    ("Le bon pH,", "un engrais mieux utilisé !"),
    en={'hook': 'Soil pH can waste your fertilizer!', 'steps': ['pH measures acidity: below 7 acidic, above 7 basic', 'Most crops prefer a pH of 6 to 7', 'Too acidic? Add lime to raise the pH', 'Test your soil about every 3 years'], 'cta': 'The right pH means better-used fertilizer!'})

# ================= 4. COUVERTURE =================
def rain(c, t, x0, x1, y0, y1, a=1):
    random.seed(5)
    c.set_source_rgba(*BLUE, a); c.set_line_width(6); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(26):
        x = x0 + random.random() * (x1 - x0); ph = random.random()
        y = y0 + ((t * 1.3 + ph) % 1) * (y1 - y0)
        c.move_to(x, y); c.line_to(x - 8, y + 34); c.stroke()

def cover(c, x0, x1, y, g, a=1):
    random.seed(8)
    for k in range(int((x1 - x0) / 40)):
        x = x0 + 20 + k * 40 + random.random() * 10
        hh = (60 + random.random() * 60) * g
        c.set_source_rgba(*(LG if k % 2 else G), a); c.set_line_width(10); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(x, y); c.curve_to(x - 10, y - hh * 0.5, x + 15, y - hh * 0.8, x + 5, y - hh); c.stroke()

def c_hook(c, t):
    soil_block(c, 140, 780, 800, 200, 1, grass=False)
    rain(c, t, 160, 920, 400, 760, ease(prog(t, 0.2, 0.6)))
    random.seed(11)
    q = ease(prog(t, 0.9, 3.5))
    for k in range(18):
        x = 180 + random.random() * 700; y = 770 + random.random() * 20
        c.arc(min(930, x + q * (300 + random.random() * 200)), y + q * 150, 10, 0, 2 * math.pi)
        c.set_source_rgba(*SOIL, 1 - q * 0.6); c.fill()
    arrow(c, 560, 880, 880, 950, RED, ease(prog(t, 1.0, 1.4)), 12)

def c1(c, t):
    a = ease(prog(t, 0.1, 0.5))
    soil_block(c, 140, 820, 800, 260, a, grass=False)
    cover(c, 140, 940, 820, ease(prog(t, 0.3, 1.4)), a)
    c.set_source_rgba(0.85, 0.75, 0.55, a); c.set_line_width(4)
    random.seed(4)
    for k in range(18):
        x = 160 + k * 44; L = 80 + random.random() * 110
        g = ease(prog(t, 0.6, 1.8))
        c.move_to(x, 830); c.curve_to(x - 15, 830 + L * 0.4 * g, x + 15, 830 + L * 0.7 * g, x, 830 + L * g); c.stroke()
    rain(c, t, 160, 920, 420, 700, ease(prog(t, 1.6, 2.0)))
    check(c, 880, 1000, 1.0, prog(t, 3.2, 3.6))

def c2(c, t):
    a = ease(prog(t, 0.1, 0.5))
    soil_block(c, 140, 820, 800, 300, a, grass=False)
    cover(c, 140, 940, 820, 1, a)
    random.seed(21)
    n = int(30 * ease(prog(t, 0.8, 2.8)))
    for k in range(30):
        x, y = 170 + random.random() * 740, 860 + random.random() * 230
        if k < n:
            c.arc(x, y, 9, 0, 2 * math.pi); c.set_source_rgba(0.18, 0.11, 0.06, 1); c.fill()
    label(c, "+ matière organique", 380, 560, 42, WHITE, BR, ease(prog(t, 1.2, 1.6)))
    label(c, "+ azote (légumineuses)", 640, 660, 42, WHITE, BLUE, ease(prog(t, 2.4, 2.8)))

def c3(c, t):
    a = ease(prog(t, 0.1, 0.5))
    # sun
    c.arc(220, 470, 70, 0, 2 * math.pi); c.set_source_rgba(*Y, a); c.fill()
    soil_block(c, 140, 1000, 800, 90, a)
    g = ease(prog(t, 0.6, 2.6))
    random.seed(6)
    for k in range(9):
        x = 190 + k * 90
        c.set_source_rgba(*(G if k % 2 else LG), a)
        c.save(); c.translate(x, 1000 - 260 * g); c.scale(1, 0.45); c.arc(0, 0, 70, 0, 2 * math.pi); c.restore(); c.fill()
        c.set_line_width(10); c.move_to(x, 1000); c.line_to(x, 1000 - 260 * g); c.stroke()
    c.rectangle(140, 1000 - 230 * g, 800, 230 * g); c.set_source_rgba(0, 0, 0, 0.18 * g); c.fill()
    weed(c, 500, 1000, 0.9 * (1 - 0.5 * g), a)
    cross(c, 500, 940, 0.8, prog(t, 2.8, 3.2))

def c4(c, t):
    items = [("Seigle", 230), ("Trèfle", 540), ("Radis", 850)]
    for k, (nm, x) in enumerate(items):
        q = pop(c, t, 0.2 + 0.4 * k, x, 760)
        rr(c, x - 140, 520, 280, 480, 30); c.set_source_rgb(1, 1, 1); c.fill()
        if k == 0:
            wheat(c, x, 900, 1.0, 1)
        elif k == 1:
            c.set_source_rgb(*G); c.set_line_width(8); c.move_to(x, 900); c.line_to(x, 760); c.stroke()
            for ang in (-math.pi / 2, math.pi / 6 - math.pi / 2 + math.pi * 2 / 3 - math.pi / 6, math.pi * 7 / 6 - math.pi / 2 + math.pi / 3 - math.pi / 3):
                pass
            for ang in (-90, 30, 150):
                r_ = math.radians(ang)
                c.arc(x + 42 * math.cos(r_), 700 + 42 * math.sin(r_), 42, 0, 2 * math.pi); c.set_source_rgb(*LG); c.fill()
            c.arc(x, 650, 22, 0, 2 * math.pi); c.set_source_rgb(0.85, 0.40, 0.55); c.fill()
        else:
            c.move_to(x - 40, 760); c.curve_to(x - 40, 860, x, 950, x, 960); c.curve_to(x, 950, x + 40, 860, x + 40, 760); c.close_path()
            c.set_source_rgb(0.95, 0.95, 0.92); c.fill()
            for sd in (-1, 1):
                c.save(); c.translate(x + sd * 30, 680); c.rotate(sd * 0.4); c.scale(0.45, 1); c.arc(0, 0, 70, 0, 2 * math.pi); c.restore()
                c.set_source_rgb(*G); c.fill()
        text_c(c, nm, x, 975, 44, DG, 1)
        c.restore()

COV = video("PLANTES DE COUVERTURE",
    (c_hook, "Un sol nu sous la pluie…", "c'est un sol qui s'en va !", None, "Solution : les plantes de couverture."),
    [(c1, "Elles protègent contre l'érosion", "Feuilles et racines retiennent la terre contre la pluie et le vent"),
     (c2, "Elles nourrissent le sol", "Plus de matière organique, et de l'azote avec les légumineuses"),
     (c3, "Elles étouffent les mauvaises herbes", "Elles prennent la place et la lumière"),
     (c4, "Exemples à essayer", "Seigle d'automne, trèfle rouge, radis fourrager")],
    ("Ne laisse jamais", "ton sol tout nu !"),
    en={'hook': 'Bare soil washes away. Cover crops are the fix!', 'steps': ['They protect the soil from erosion', 'They add organic matter, and legumes add nitrogen', 'They smother weeds', 'Try fall rye, red clover or forage radish'], 'cta': 'Never leave your soil bare!'})

# ================= 5. NPK =================
def n_hook(c, t):
    q = pop(c, t, 0.05, 540, 720); sack(c, 540, 720, 1.4, "10-10-10", 1, size=58); c.restore()
    for k, (x, y) in enumerate([(250, 520), (830, 560), (870, 900)]):
        text_c(c, "?", x, y, 120, Y, ease(prog(t, 0.8 + 0.3 * k, 1.1 + 0.3 * k)))

def bigletter(c, t, L, col, x=250, y=760):
    q = pop(c, t, 0.15, x, y)
    c.arc(x, y, 140, 0, 2 * math.pi); c.set_source_rgb(*col); c.fill()
    text_c(c, L, x, y + 60, 170, WHITE, 1); c.restore()

def n1(c, t):
    bigletter(c, t, "N", G)
    soil_block(c, 560, 1000, 380, 70)
    sprout(c, 750, 990, 0.3 + 0.7 * ease(prog(t, 0.6, 2.6)))
    label(c, "azote", 250, 1000, 48, WHITE, G, ease(prog(t, 0.6, 1.0)))

def n2(c, t):
    bigletter(c, t, "P", (0.85, 0.45, 0.20))
    soil_block(c, 560, 820, 380, 300)
    sprout(c, 750, 815, 0.75)
    c.set_source_rgb(0.85, 0.75, 0.55); c.set_line_width(6); c.set_line_cap(cairo.LINE_CAP_ROUND)
    g = ease(prog(t, 0.6, 2.6))
    for dx, L in [(-90, 200), (-40, 260), (0, 280), (50, 250), (100, 190)]:
        c.move_to(750, 820); c.curve_to(750 + dx * 0.3 * g, 820 + L * 0.4 * g, 750 + dx * g, 820 + L * 0.7 * g, 750 + dx * g, 820 + L * g); c.stroke()
    label(c, "phosphore", 250, 1000, 48, WHITE, (0.85, 0.45, 0.20), ease(prog(t, 0.6, 1.0)))

def n3(c, t):
    bigletter(c, t, "K", (0.45, 0.30, 0.65))
    soil_block(c, 560, 1000, 380, 70)
    sprout(c, 750, 990, 1)
    sp = ease(prog(t, 1.0, 1.6))
    c.save(); c.translate(750, 830); c.scale(sp, sp)
    c.move_to(0, -230); c.curve_to(110, -200, 150, -190, 160, -170); c.curve_to(160, 0, 100, 120, 0, 180)
    c.curve_to(-100, 120, -160, 0, -160, -170); c.curve_to(-150, -190, -110, -200, 0, -230); c.close_path()
    c.set_source_rgba(0.45, 0.30, 0.65, 0.25); c.fill_preserve(); c.set_source_rgb(0.45, 0.30, 0.65); c.set_line_width(8); c.stroke()
    c.restore()
    label(c, "potassium", 250, 1000, 48, WHITE, (0.45, 0.30, 0.65), ease(prog(t, 0.6, 1.0)))
    for k, (x, y) in enumerate([(930, 560), (590, 600)]):
        drop(c, x, y, 0.7, BLUE, ease(prog(t, 2.0 + 0.3 * k, 2.3 + 0.3 * k)))

def n4(c, t):
    q = pop(c, t, 0.1, 290, 760); sack(c, 290, 760, 1.0, "10-10-10", 1, size=46); c.restore()
    label(c, "20 kg", 290, 1000, 46, WHITE, BR, ease(prog(t, 0.4, 0.8)))
    arrow(c, 460, 760, 590, 760, Y, ease(prog(t, 1.0, 1.4)), 14)
    p_ = ease(prog(t, 1.3, 1.7))
    rr(c, 640, 460, 300, 600, 30); c.set_source_rgba(1, 1, 1, p_); c.fill()
    fill = ease(prog(t, 1.6, 2.8))
    hh = 540 * 0.10 * fill
    c.rectangle(670, 1030 - hh, 240, hh); c.set_source_rgba(*G, p_); c.fill()
    kg = 2.0 * fill
    text_c(c, f"{kg:.1f} kg".replace(".", ","), 790, 900, 72, G, p_)
    text_c(c, "d'azote (N)", 790, 960, 40, DG, p_)
    text_c(c, "10 %", 790, 620, 80, DG, ease(prog(t, 1.8, 2.2)))

NPK = video("N-P-K : L'ENGRAIS",
    (n_hook, "Sur chaque sac d'engrais…", "3 chiffres.", "Mais ils veulent dire quoi ?", "On décode ça ensemble."),
    [(n1, "1er chiffre : N, l'azote", "Pour les feuilles et la croissance"),
     (n2, "2e chiffre : P, le phosphore", "Pour les racines et l'énergie de la plante"),
     (n3, "3e chiffre : K, le potassium", "Pour la résistance : eau, maladies, froid"),
     (n4, "Ce sont des % du poids du sac", "20 kg de 10-10-10 = 2 kg d'azote (P et K exprimés en P2O5 et K2O)")],
    ("Lis l'étiquette,", "nourris mieux tes plantes !"),
    en={'hook': '3 numbers on every fertilizer bag. What do they mean?', 'steps': ['1st number: N, nitrogen, for leaves and growth', '2nd number: P, phosphorus, for roots and energy', '3rd number: K, potassium, for plant resilience', '% of bag weight: 20 kg of 10-10-10 = 2 kg of N'], 'cta': 'Read the label, feed your plants better!'})

# ================= 6. PIÈGE JAUNE =================
def y_hook(c, t):
    q = pop(c, t, 0.05, 540, 740); yellow_card(c, 540, 740, 400, 480); c.restore()
    random.seed(30)
    n = int(18 * ease(prog(t, 0.6, 3.6)))
    for k in range(18):
        x, y = 380 + random.random() * 320, 540 + random.random() * 400
        if k < n: bug(c, x, y, 0.6, 1, wing=0)

def y1(c, t):
    yellow_card(c, 540, 760, 360, 480, ease(prog(t, 0.1, 0.5)))
    random.seed(31)
    for k in range(9):
        sx, sy = random.choice([(-100, 300 + random.random() * 900), (1180, 300 + random.random() * 900)])
        tx, ty = 420 + random.random() * 240, 580 + random.random() * 360
        st = 0.6 + k * 0.3; q = ease(prog(t, st, st + 1.4))
        x = sx + (tx - sx) * q + (1 - q) * 40 * math.sin(t * 6 + k); y = sy + (ty - sy) * q
        bug(c, x, y, 0.6, 1, wing=t * 30 + k if q < 1 else 0)
    names = ["pucerons ailés", "aleurodes", "thrips", "mouches"]
    for k, nm in enumerate(names):
        x = 220 if k % 2 == 0 else 860; y = 470 + (k // 2) * 560
        label(c, nm, x, y, 36, DG, WHITE, ease(prog(t, 2.2 + 0.3 * k, 2.6 + 0.3 * k)))

def y2(c, t):
    q = pop(c, t, 0.1, 540, 760)
    rr(c, 190, 420, 700, 700, 40); c.set_source_rgb(0.98, 0.85, 0.10); c.fill(); c.restore()
    land = ease(prog(t, 0.8, 1.6))
    bug(c, 540, 360 + 400 * land, 3.0, 1, wing=t * 30 if land < 1 else 0)
    shine = prog(t, 1.8, 2.6)
    for k in range(6):
        x = 300 + k * 90
        c.arc(x, 1010 - (k % 2) * 40, 18, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, 0.6 * shine); c.fill()
    label(c, "colle qui ne sèche pas", 540, 1060, 42, WHITE, DG, ease(prog(t, 2.0, 2.4)))

def y3(c, t):
    a = ease(prog(t, 0.1, 0.5))
    rr(c, 140, 430, 800, 700, 36); c.set_source_rgba(1, 1, 1, a); c.fill()
    vals = [3, 5, 12, 26]
    for k, v in enumerate(vals):
        x = 230 + k * 180; g = ease(prog(t, 0.6 + 0.4 * k, 1.1 + 0.4 * k))
        hh = 16 * v * g
        rr(c, x, 1000 - hh, 120, hh + 1, 12); c.set_source_rgba(*(RED if v > 20 else G), a); c.fill()
        text_c(c, f"S{k+1}", x + 60, 1060, 40, DG, a)
        if g > 0.9: text_c(c, str(v), x + 60, 990 - hh, 44, DG, a)
    label(c, "Il faut agir !", 540, 520, 44, WHITE, RED, ease(prog(t, 2.6, 3.0)))

def y4(c, t):
    a = ease(prog(t, 0.1, 0.5))
    soil_block(c, 240, 1080, 600, 60, a)
    g = 0.5 + 0.5 * ease(prog(t, 1.5, 3.5))
    top = 1080 - 330 * g
    c.set_source_rgba(*G, a); c.set_line_width(14); c.move_to(540, 1080); c.line_to(540, top); c.stroke()
    for k in range(4):
        yy = 1080 - (k + 1) * 330 * g / 4.5
        for sd in (-1, 1):
            c.save(); c.translate(540 + sd * 70, yy); c.rotate(sd * -0.3); c.scale(1, 0.4)
            c.arc(0, 0, 75, 0, 2 * math.pi); c.restore(); c.set_source_rgba(*LG, a); c.fill()
    cy = top - 170
    c.set_source_rgba(0.5, 0.4, 0.3, a); c.set_line_width(10); c.move_to(820, 1080); c.line_to(820, 380); c.stroke()
    c.move_to(820, cy - 100); c.line_to(700, cy - 100); c.stroke()
    yellow_card(c, 700, cy + 10, 150, 200, a)
    label(c, "juste au-dessus", 300, cy, 40, DG, WHITE, ease(prog(t, 0.8, 1.2)))

TRAP = video("LE PIÈGE JAUNE",
    (y_hook, "Pourquoi ce carton jaune", "attrape autant d'insectes ?", None, "Voici le secret du piège jaune."),
    [(y1, "Le jaune attire les insectes", "Pucerons ailés, aleurodes, thrips, petites mouches…"),
     (y2, "Ils restent collés", "Le carton est couvert d'une colle qui ne sèche pas"),
     (y3, "C'est un outil de dépistage", "Compte les insectes chaque semaine pour savoir quand agir"),
     (y4, "Place-le juste au-dessus des plantes", "Et remonte-le à mesure qu'elles poussent")],
    ("Un carton jaune,", "un œil sur tes ravageurs !"),
    en={'hook': 'Why does this yellow card catch so many insects?', 'steps': ['The colour yellow attracts many insects', 'They get stuck in glue that never dries', 'A scouting tool: count insects every week', 'Hang it just above the plants, raise it as they grow'], 'cta': 'A yellow card keeps an eye on your pests!'})

# ================= 7. COMPOST =================
def k_hook(c, t):
    bin_(c, 540, 800, 1.0, fill=ease(prog(t, 0.6, 3.2)) * 0.7, dark=t > 2.4)
    for k in range(5):
        st = 0.2 + k * 0.4; q = prog(t, st, st + 0.6)
        if 0 < q < 1:
            peel(c, 400 + k * 70, 380 + q * q * 380, 0.9, k % 3, 1, rot=q * 3)
    sp = ease(prog(t, 2.8, 3.6))
    if sp > 0: sprout(c, 540, 680, sp * 0.8)

def k1(c, t):
    a = ease(prog(t, 0.1, 0.5))
    label(c, "VERT", 280, 470, 48, WHITE, G, a); label(c, "BRUN", 800, 470, 48, WHITE, BR, a)
    random.seed(41)
    for k in range(5):
        q = pop(c, t, 0.3 + 0.15 * k, 220 + (k % 3) * 70, 620 + (k // 3) * 110)
        peel(c, 220 + (k % 3) * 70, 620 + (k // 3) * 110, 0.8, k % 2, 1); c.restore()
        q = pop(c, t, 0.4 + 0.15 * k, 740 + (k % 3) * 70, 620 + (k // 3) * 110)
        peel(c, 740 + (k % 3) * 70, 620 + (k // 3) * 110, 0.9, 2, 1, rot=k); c.restore()
    text_c(c, "épluchures, gazon", 280, 900, 36, DG, ease(prog(t, 1.2, 1.6)), bold=False)
    text_c(c, "feuilles, paille", 800, 900, 36, DG, ease(prog(t, 1.2, 1.6)), bold=False)
    text_c(c, "+", 540, 700, 140, DG, ease(prog(t, 1.0, 1.4)))
    label(c, "Pas de viande, poisson ni produits laitiers", 540, 1060, 34, WHITE, RED, ease(prog(t, 2.6, 3.0)))

def k2(c, t):
    q = pop(c, t, 0.1, 540, 700)
    sq = 0.5 + 0.5 * (1 - 0.25 * ease(prog(t, 1.0, 1.8)))
    c.save(); c.translate(540, 700); c.scale(1, sq * 1.2)
    rr(c, -220, -110, 440, 220, 40); c.set_source_rgb(0.98, 0.85, 0.35); c.fill()
    random.seed(2)
    for _ in range(40):
        c.arc(-200 + random.random() * 400, -90 + random.random() * 180, 6 + random.random() * 8, 0, 2 * math.pi)
        c.set_source_rgb(0.90, 0.74, 0.28); c.fill()
    c.restore(); c.restore()
    for k in range(3):
        st = 1.6 + k * 0.5; qq = prog(t, st, st + 0.6)
        if 0 < qq < 1: drop(c, 470 + k * 70, 860 + qq * 200, 0.7, BLUE, 1 - qq * 0.5)
    label(c, "humide, pas détrempé", 540, 1130, 42, WHITE, BLUE, ease(prog(t, 2.2, 2.6)))

def k3(c, t):
    a = ease(prog(t, 0.1, 0.5))
    c.move_to(140, 1100); c.curve_to(220, 700, 600, 700, 680, 1100); c.close_path()
    c.set_source_rgba(0.35, 0.24, 0.12, a); c.fill()
    # fork turning
    ang = math.sin(max(0, t - 0.6) * 4) * 0.4 * ease(prog(t, 0.6, 1.0))
    c.save(); c.translate(430, 840); c.rotate(-0.5 + ang)
    c.set_source_rgba(0.55, 0.4, 0.25, a); c.set_line_width(14); c.move_to(0, 0); c.line_to(0, -380); c.stroke()
    c.set_source_rgba(0.55, 0.57, 0.6, a); c.set_line_width(9)
    for dx in (-36, -12, 12, 36):
        c.move_to(dx, 0); c.line_to(dx, 90); c.stroke()
    c.move_to(-40, 0); c.line_to(40, 0); c.stroke()
    c.restore()
    # steam
    for k in range(3):
        ph = (t * 0.6 + k / 3) % 1
        c.move_to(320 + k * 90, 760 - ph * 200)
        c.curve_to(300 + k * 90, 730 - ph * 200, 340 + k * 90, 700 - ph * 200, 320 + k * 90, 670 - ph * 200)
        c.set_source_rgba(1, 1, 1, 0.8 * (1 - ph) * prog(t, 1.5, 2)); c.set_line_width(8); c.stroke()
    lv = 0.2 + 0.7 * ease(prog(t, 1.2, 3.2))
    temp = int(15 + 50 * ease(prog(t, 1.2, 3.2)))
    thermo(c, 820, 1000, lv, a, f"{temp} °C")

def k4(c, t):
    m = 1 + int(5 * ease(prog(t, 0.5, 2.5)))
    calendar(c, 290, 760, 1.2, f"{m} mois", ease(prog(t, 0.1, 0.5)))
    q = pop(c, t, 0.4, 760, 800)
    c.move_to(580, 960); c.curve_to(640, 720, 880, 720, 940, 960); c.close_path()
    c.set_source_rgb(0.22, 0.14, 0.08); c.fill(); c.restore()
    sprout(c, 760, 800, prog(t, 2.6, 4.0) * 0.8)
    label(c, "odeur de terre de forêt", 540, 1120, 40, DG, WHITE, ease(prog(t, 3.0, 3.4)))

COMP = video("LE COMPOST",
    (k_hook, "Tes épluchures à la poubelle ?", "C'est de l'engrais gratuit !", None, "Fais ton compost en 4 étapes."),
    [(k1, "Mélange vert et brun", "Vert = riche en azote. Brun = riche en carbone"),
     (k2, "Garde-le humide", "Comme une éponge essorée"),
     (k3, "Retourne-le pour l'aérer", "Les microbes travaillent : le tas peut dépasser 55 °C"),
     (k4, "Prêt en quelques mois", "Brun foncé, friable, il sent la terre")],
    ("Moins de déchets,", "plus de fertilité !"),
    en={'hook': "Food scraps in the trash? That's free fertilizer!", 'steps': ['Mix greens (nitrogen) and browns (carbon)', 'Keep it moist like a wrung-out sponge', 'Turn it for air: the pile can top 55 °C', 'Ready in a few months: dark and earthy-smelling'], 'cta': 'Less waste, more fertility!'})

VIDEOS = {"rotation": ROT, "hydroponie": HYD, "ph": PH, "couverture": COV, "npk": NPK, "piege": TRAP, "compost": COMP}

def draw2(fn, t, D, first):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(surf)
    fn(c, t, D); fade(c, t, D, fin=0.0 if first else 0.25); return surf

def render_scenes(scenes, workdir):
    """Rend une vidéo (liste de scènes) en fichiers MP4 par scène; retourne (list.txt, durée)."""
    os.makedirs(workdir, exist_ok=True)
    files = []
    for i, (nm, fn, D) in enumerate(scenes):
        out = f"{workdir}/{i}.mp4"; tmp = out + ".part.mp4"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
                              "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                              "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
        for f in range(int(round(D * FPS))):
            surf = draw2(fn, f / FPS, D, i == 0); surf.flush()   # garder la surface en vie pendant la copie
            p.stdin.write(bytes(surf.get_data()))
        p.stdin.close()
        if p.wait() != 0: raise RuntimeError(f"ffmpeg a échoué pour la scène {i}")
        os.replace(tmp, out); files.append(out)
    lst = f"{workdir}/list.txt"
    with open(lst, "w") as fh:
        for f in files: fh.write(f"file '{os.path.abspath(f)}'\n")
    return lst, sum(D for _, _, D in scenes)

def contact_sheet(scenes, path):
    """Image de contrôle : une vignette par scène (fin de scène)."""
    from PIL import Image
    ims = []
    for i, (nm, fn, D) in enumerate(scenes):
        draw2(fn, D - 0.6, D, i == 0).write_to_png("/tmp/_cs.png")
        ims.append(Image.open("/tmp/_cs.png").convert("RGB").resize((360, 640)))
    m = Image.new("RGB", (360 * len(ims), 640))
    for i, im in enumerate(ims): m.paste(im, (360 * i, 0))
    m.save(path)

if __name__ == "__main__":
    print("Exemples de vidéos :", ", ".join(VIDEOS))
