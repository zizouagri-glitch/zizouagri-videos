# Vidéo spéciale « Bonne année 2027 » (demande d'Ibou, 31 déc. 2026). Hors calendrier quotidien.
# Construire : python3 moteur/construire.py semaines/bonne-annee-2027/semaine.py
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "moteur"))
from photos import *  # noqa
from photos import _carte

OR = (1.0, 0.82, 0.30)
LBL = "ZIZOUAGRI"
_r = random.Random(2027)
PAILLETTES = [(_r.random() * W, _r.random() * H, _r.uniform(60, 170), _r.uniform(3, 9), _r.random() * 6.28,
               _r.choice([OR, (1, 0.95, 0.75), (0.62, 0.85, 0.45)])) for _ in range(70)]

def paillettes(c, t):
    """Pluie de confettis dorés, lente et légère."""
    for x, y, v, r, ph, col in PAILLETTES:
        yy = (y + v * t) % (H + 40) - 20; xx = x + 25 * math.sin(t * 1.3 + ph)
        c.save(); c.translate(xx, yy); c.rotate(ph + t * 2); c.scale(1, 0.35 + 0.65 * abs(math.sin(t * 3 + ph)))
        c.rectangle(-r, -r, 2 * r, 2 * r); c.set_source_rgba(*col, 0.85); c.fill(); c.restore()

def titre(c, t, a, haut, y, taille=112):
    """« Bonne année » + 2027 en or, avec ombre."""
    p, d = appear(t, a, 0.5); q = back(prog(t, a + 0.4, a + 1.0)); al = ease(prog(t, a + 0.4, a + 0.7))
    for dx, col, k in ((6, (0, 0, 0), 0.6), (0, WHITE, 1)): text_c(c, haut, W / 2 + dx, y + d + dx, taille, col, p * k)
    c.save(); c.translate(W / 2, y + 270); c.scale(max(q, .01), max(q, .01))
    for dx, col, k in ((8, (0, 0, 0), 0.6), (0, OR, 1)): text_c(c, "2027", dx, dx, 300, col, al * k)
    c.restore()

def ouverture(c, t, D):
    fond(c, t, D, "an-feux3.jpg", 1)
    c.rectangle(0, 0, W, H); c.set_source_rgba(0, 0, 0, 0.18); c.fill()
    paillettes(c, t); header2(c, t, LBL, None); titre(c, t, 0.3, "Bonne année", 1070)

def voeu(photo, grand, petit, sens):
    def f(c, t, D):
        fond(c, t, D, photo, sens); paillettes(c, t); header2(c, t, LBL, None); caption2(c, t, 0.3, grand, petit)
    return f

def fin(c, t, D):
    fond(c, t, D, "an-feux1.jpg", -1); paillettes(c, t); header2(c, t, LBL, None)
    titre(c, t, 0.2, "Bonne année", 880)
    p, d = appear(t, 1.8, 0.5); s = 1 + 0.04 * math.sin(max(0, t - 2.4) * 5)
    c.save(); c.translate(W / 2, 1390 + d); c.scale(s, s)
    rr(c, -400, -110, 800, 220, 60); c.set_source_rgba(*G, p); c.fill()
    text_c(c, "Abonne-toi", 0, 0, 84, CREAM, p); text_c(c, "pour une astuce agricole chaque jour", 0, 62, 38, CREAM, p, bold=False)
    c.restore()

NOM = "special-bonne-annee-2027"
VIDEOS = {NOM: [
    ("h", ouverture, 4.8),
    ("p1", voeu("fraise-gel.jpg", "Merci d'être là !", "Chaque message me fait plaisir", 1), 6.2),
    ("p2", voeu("germ-fin.jpg", "Santé, paix et projets", "Que tout ce que tu sèmes pousse bien", -1), 6.0),
    ("p3", voeu("cons-pommes.jpg", "Des récoltes généreuses", "Une terre fertile, toute l'année", 1), 6.0),
    ("c", fin, 6.5)]}
NARRATION = {NOM: [
    ("Bonne année deux mille vingt-sept, de la part de Zizou Agri !",
     "Bonne année 2027, | de la part de ZizouAgri !", "Happy New Year 2027, | from ZizouAgri!"),
    ("Merci d'être là ! Chaque vue, chaque message et chaque abonnement me donne de l'énergie.",
     "Merci d'être là ! | Chaque vue, chaque message | et chaque abonnement me donne de l'énergie.",
     "Thank you for being here! | Every view, every message | and every subscription gives me energy."),
    ("Je te souhaite la santé, la paix, et des projets qui poussent bien.",
     "Je te souhaite la santé, la paix, | et des projets qui poussent bien.",
     "I wish you health, peace, | and projects that grow well."),
    ("Que ta terre soit fertile, et tes récoltes généreuses, toute l'année.",
     "Que ta terre soit fertile, | et tes récoltes généreuses, toute l'année.",
     "May your soil be fertile | and your harvests generous, all year long."),
    ("Bonne année ! Et abonne-toi, pour une astuce agricole chaque jour !",
     "Bonne année ! | Et abonne-toi, pour une astuce agricole | chaque jour !",
     "Happy New Year! | And subscribe for a farming tip | every day!")]}
