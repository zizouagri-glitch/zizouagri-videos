"""Mode « photo » : de vraies photos (ou clips vidéo) en plein écran à la place des illustrations dessinées.

Chaque scène a une photo de fond avec un lent zoom (effet Ken Burns) ; le bandeau du sujet,
l'étape n/4, les légendes, la voix off et les sous-titres FR/EN restent comme avant.

Utilisation dans semaines/<date>/semaine.py :

    from photos import video_photo
    VIDEOS = {"09-compost": video_photo("LE COMPOST",
        hook=("Tes épluchures à la poubelle ?", "C'est de l'engrais gratuit !", "Fais ton compost en 4 étapes."),
        steps=[("Mélange vert et brun", "Vert = azote. Brun = carbone"), ... 4 étapes ...],
        cta=("Moins de déchets,", "plus de fertilité !"),
        photos=["compost-epluchures.jpg", ... 6 fichiers : accroche, étapes 1 à 4, fin ...])}

Les fichiers sont cherchés dans photos/ à la racine du dépôt (ou chemin absolu).
Si le sujet n'est pas au centre : ("photo.jpg", 0.9) au lieu de "photo.jpg" (0 = cadrer à gauche, 1 = à droite).
Un fichier .mp4/.mov (par ex. un clip filmé au téléphone) marche aussi : il est recadré en vertical.
Chaque photo doit avoir sa ligne dans photos/credits.json (auteur, licence, lien) :
`python3 moteur/photos.py credits <fichiers...>` affiche le texte des crédits à coller dans la description.
"""
import os, sys, json, math, subprocess
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bibliotheque import *  # noqa  (header2, caption2, W, H, couleurs, cairo...)

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOSSIER = os.path.join(RACINE, "photos")
ZOOM = 1.10          # agrandissement final du zoom lent
_cache = {}

def _chemin(nom):
    return nom if os.path.isabs(nom) else os.path.join(DOSSIER, nom)

def _surface(arr):
    """tableau HxWx3 uint8 -> ImageSurface cairo (garde le tampon en vie)."""
    h, w, _ = arr.shape
    buf = np.empty((h, w, 4), np.uint8); buf[..., 0] = arr[..., 2]; buf[..., 1] = arr[..., 1]; buf[..., 2] = arr[..., 0]; buf[..., 3] = 255
    s = cairo.ImageSurface.create_for_data(memoryview(buf).cast("B"), cairo.FORMAT_RGB24, w, h, w * 4); s._buf = buf
    return s

def _photo(nom, cadre=0.5):
    """Photo recadrée en 1080x1920 (centre horizontal `cadre` 0..1), avec marge pour le zoom."""
    k = (nom, cadre)
    if k not in _cache:
        im = Image.open(_chemin(nom)).convert("RGB")
        tw, th = int(W * ZOOM), int(H * ZOOM)
        s = max(tw / im.width, th / im.height); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        x = int((im.width - tw) * cadre); y = (im.height - th) // 2
        _cache[k] = _surface(np.asarray(im.crop((x, y, x + tw, y + th))))
    return _cache[k]

class _Clip:
    """Lit un clip vidéo image par image (recadré 1080x1920) au fil du rendu."""
    def __init__(self, nom):
        self.nom, self.p, self.i, self.img = _chemin(nom), None, -1, None
    def _ouvrir(self, i):
        if self.p: self.p.kill()
        vf = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS}"
        self.p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-ss", str(i / FPS), "-stream_loop", "-1", "-i", self.nom,
                                   "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        self.i = i - 1
    def image(self, t):
        i = int(t * FPS)
        if self.p is None or i < self.i or i > self.i + 15: self._ouvrir(i)
        while self.i < i:
            b = self.p.stdout.read(W * H * 3)
            if len(b) < W * H * 3: break
            self.img = _surface(np.frombuffer(b, np.uint8).reshape(H, W, 3).copy()); self.i += 1
        return self.img

def fond(c, t, D, nom, sens=1, cadre=0.5):
    """Photo (zoom lent avant/arrière selon `sens`) ou clip en plein écran + dégradés pour lire le texte."""
    if isinstance(nom, tuple): nom, cadre = nom   # ("photo.jpg", 0.9) : cadrage horizontal, 0 = gauche, 1 = droite
    if nom.lower().endswith((".mp4", ".mov", ".m4v")):
        if nom not in _cache: _cache[nom] = _Clip(nom)
        c.set_source_surface(_cache[nom].image(t), 0, 0); c.paint()
    else:
        s = _photo(nom, cadre); q = ease(prog(t, 0, D)) * 0.6 + prog(t, 0, D) * 0.4
        z = 1 / ZOOM + (1 - 1 / ZOOM) * (q if sens > 0 else 1 - q)   # 1/ZOOM -> 1 (zoom avant)
        c.save(); c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-s.get_width() / 2, -s.get_height() / 2)
        c.set_source_surface(s, 0, 0); c.paint(); c.restore()
    for y0, y1, a0, a1 in ((0, 520, 0.55, 0), (1150, H, 0, 0.55)):
        g = cairo.LinearGradient(0, y0, 0, y1); g.add_color_stop_rgba(0, 0.05, 0.1, 0.05, a0); g.add_color_stop_rgba(1, 0.05, 0.1, 0.05, a1)
        c.rectangle(0, y0, W, y1 - y0); c.set_source(g); c.fill()

def _carte(c, lignes, top, p, dy, fond_col=WHITE, alpha=0.94):
    """lignes : [(texte, taille, couleur, gras)] ; dessine une carte arrondie centrée. Retourne le bas."""
    lignes = [(s.replace(" !", "\u00a0!").replace(" ?", "\u00a0?"), sz, col, b) for s, sz, col, b in lignes]   # pas de « ! » seul en début de ligne
    hs = [len(wrap(c, s, sz, 860, b)) * sz * 1.2 for s, sz, _, b in lignes]
    h = 70 + sum(hs) + 16 * (len(lignes) - 1)
    rr(c, 80, top + dy, W - 160, h, 40); c.set_source_rgba(*fond_col, alpha * p); c.fill()
    y = top + 35 + dy
    for (s, sz, col, b), hh in zip(lignes, hs):
        para(c, s, W / 2, y + sz * 0.9, sz, col, p, bold=b, maxw=860, lh=1.2); y += hh + 16
    return top + h

def photo_hook(lbl, photo, ligne1, grand, bandeau, ligne2=None):
    def f(c, t, D):
        fond(c, t, D, photo, 1); header2(c, t, lbl, None)
        p1, d1 = appear(t, 0.3, 0.45)
        lignes = [(ligne1, 54, BR, False), (grand, 80, DG, True)] + ([(ligne2, 52, G, True)] if ligne2 else [])
        bas = _carte(c, lignes, 980 if not ligne2 else 900, p1, d1)
        p4, d4 = appear(t, 2.6, 0.5)
        if bandeau: _carte(c, [(bandeau, 56, CREAM, True)], bas + 40, p4, d4, DG, 0.95)
    return f

def photo_step(lbl, n, photo, grand, petit, sens):
    def f(c, t, D):
        fond(c, t, D, photo, sens); header2(c, t, lbl, n)
        caption2(c, t, 0.4, grand, petit)
    return f

def photo_cta(photo, l1, l2):
    def f(c, t, D):
        fond(c, t, D, photo, -1)
        p, d = appear(t, 0.4, 0.5)
        _carte(c, [(l1, 60, BR, False), (l2, 76, DG, True)], 330, p, d)
        p2, d2 = appear(t, 1.6, 0.5)
        sc = 1 + 0.04 * math.sin(max(0, t - 2.2) * 5)
        c.save(); c.translate(W / 2, 1230 + d2); c.scale(sc, sc)
        rr(c, -400, -110, 800, 220, 60); c.set_source_rgba(*G, p2); c.fill()
        text_c(c, "Abonne-toi", 0, 0, 84, CREAM, p2)
        text_c(c, "pour une astuce agricole", 0, 62, 40, CREAM, p2, bold=False)
        c.restore()
        rr(c, W / 2 - 230, 1365 + d2, 460, 90, 45); c.set_source_rgba(*WHITE, 0.94 * p2); c.fill()
        text_c(c, "chaque jour", W / 2, 1430 + d2, 56, DG, p2)
    return f

def video_photo(lbl, hook, steps, cta, photos):
    """Même découpage que video() (accroche 4,5 s, 4 étapes de 7 s, fin 5 s), mais sur photos.
    hook = (ligne1, grand, bandeau) ou (ligne1, grand, bandeau, ligne2) ; steps = [(grand, petit)] x4 ; cta = (l1, l2) ; photos = 6 noms de fichiers."""
    assert len(photos) == len(steps) + 2, "il faut une photo pour l'accroche, une par étape et une pour la fin"
    for ph in [x[0] if isinstance(x, tuple) else x for x in photos]:
        if not os.path.exists(_chemin(ph)): print("ATTENTION photo introuvable :", ph)
    sc = [("h", photo_hook(lbl, photos[0], *hook), 4.5)]
    for i, (g, p) in enumerate(steps):
        sc.append((f"p{i+1}", photo_step(lbl, i + 1, photos[i + 1], g, p, 1 if i % 2 == 0 else -1), 7.0))
    sc.append(("c", photo_cta(photos[-1], *cta), 5.0))
    return sc

def credits(noms):
    """Texte des crédits photo à mettre dans la description YouTube."""
    cr = json.load(open(os.path.join(DOSSIER, "credits.json"), encoding="utf-8"))
    lignes = []
    for n in dict.fromkeys(os.path.basename(x) for x in noms):
        if n not in cr: raise SystemExit(f"crédit manquant pour {n} dans photos/credits.json")
        e = cr[n]
        if n.startswith("_"): continue
        if e.get("auteur"): lignes.append(f"{e['auteur']}, {e['licence']}, {e['lien']}")
    return "Photos : Wikimedia Commons\n" + "\n".join("- " + l for l in lignes) if lignes else ""

# ---------- Wikimedia Commons (recherche et téléchargement) ----------
UA = {"User-Agent": "ZizouAgriVideos/1.0 (https://github.com/zizouagri-glitch/zizouagri-videos; educational shorts) python-urllib"}

class TropLong(Exception): pass

def _get(url, max_attente=None):
    """Télécharge en respectant la limite de débit de Wikimedia (attend sur 429 et « trop occupé »)."""
    import urllib.request, urllib.error, time
    for _ in range(15):
        try:
            d = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120).read()
        except urllib.error.HTTPError as e:
            if e.code != 429: raise
            w = int(e.headers.get("retry-after", 30))
            if max_attente and w > max_attente: raise TropLong(w)
            print(f"(Wikimedia : attente {w} s)", file=sys.stderr); time.sleep(w + 2); continue
        if url.startswith("https://commons.wikimedia.org/w/api.php"):
            j = json.loads(d)
            if "error" in j: print("(Wikimedia occupé, nouvel essai)", file=sys.stderr); time.sleep(20); continue
            return j
        return d
    raise SystemExit("Wikimedia ne répond pas, réessayer plus tard")

def _api(**p):
    import urllib.parse
    p.update(action="query", format="json")
    return _get("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(p))

def chercher(cat, n=60):
    """Photos JPEG (>= 1600 px) d'une catégorie Commons : [(titre, largeur, hauteur, url_apercu)]."""
    cat = cat if cat.startswith("Category:") else "Category:" + cat
    r = _api(generator="categorymembers", gcmtitle=cat, gcmtype="file", gcmlimit=n, prop="imageinfo", iiprop="url|size|mime", iiurlwidth=330)
    out = []
    for pg in r.get("query", {}).get("pages", {}).values():
        ii = (pg.get("imageinfo") or [{}])[0]
        if ii.get("mime") == "image/jpeg" and max(ii["width"], ii["height"]) >= 1600:
            out.append((pg["title"][5:], ii["width"], ii["height"], ii["thumburl"].split("?")[0].replace("thumb.wikimedia.org", "upload.wikimedia.org")))
    return sorted(out)

def souscats(cat):
    cat = cat if cat.startswith("Category:") else "Category:" + cat
    return [c["title"] for c in _api(list="categorymembers", cmtitle=cat, cmtype="subcat", cmlimit=100)["query"]["categorymembers"]]

def apercus(cat, sortie):
    """Planche d'aperçus numérotés d'une catégorie (pour choisir en regardant)."""
    import io, time
    from PIL import ImageDraw
    items = chercher(cat); cw, ch = 260, 220
    sheet = Image.new("RGB", (6 * cw, max(1, (len(items) + 5) // 6) * ch), "white"); d = ImageDraw.Draw(sheet)
    for i, (t, w, h, u) in enumerate(items):
        im = Image.open(io.BytesIO(_get(u))).convert("RGB"); im.thumbnail((cw - 6, ch - 26))
        x, y = (i % 6) * cw, (i // 6) * ch; sheet.paste(im, (x + 3, y + 3)); d.text((x + 3, y + ch - 20), f"{i} {t[:34]}", fill="black")
        print(i, t, w, h); time.sleep(1)
    sheet.save(sortie, quality=80)

def telecharger(nom, titre):
    """Télécharge la photo `titre` de Commons dans photos/<nom> (2560 px max) et ajoute son crédit dans photos/credits.json."""
    import io, re, html
    titre = titre[5:] if titre.startswith("File:") else titre
    r = _api(titles="File:" + titre, prop="imageinfo", iiprop="url|size|extmetadata")
    pg = next(iter(r["query"]["pages"].values()))
    if "imageinfo" not in pg: raise SystemExit(f"introuvable sur Commons : {titre}")
    ii = pg["imageinfo"][0]; m = ii["extmetadata"]; g = lambda k: (m.get(k) or {}).get("value")
    lic = g("LicenseShortName") or ""
    if not re.match(r"(CC0|Public domain|CC BY(-SA)? [0-9.]+|PD)", lic, re.I): raise SystemExit(f"licence non acceptée : {lic}")
    u = ii["url"].split("?")[0]
    vignette = lambda t: u.replace("/commons/", "/commons/thumb/", 1) + f"/{t}px-" + u.rsplit("/", 1)[1]   # tailles standard seulement
    try: brut = _get(vignette(1920) if ii["width"] > 1920 else u, max_attente=120)
    except TropLong:
        t = next((t for t in (1280, 960, 500) if t < ii["width"]), None)
        if not t: raise SystemExit("photo bloquée, réessayer plus tard")
        print(f"(grande taille bloquée, essai en {t} px)", file=sys.stderr); brut = _get(vignette(t))
    im = Image.open(io.BytesIO(brut)).convert("RGB"); im.thumbnail((2560, 2560))
    os.makedirs(DOSSIER, exist_ok=True); im.save(os.path.join(DOSSIER, nom), quality=85)
    fc = os.path.join(DOSSIER, "credits.json"); cr = json.load(open(fc, encoding="utf-8")) if os.path.exists(fc) else {}
    strip = lambda x: html.unescape(re.sub("<[^>]+>", "", x or "")).strip()
    cr[nom] = dict(titre=titre, auteur=strip(g("Artist")), licence=lic, lien=ii["descriptionurl"])
    json.dump(dict(sorted(cr.items())), open(fc, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("ok", nom, im.size, lic)

if __name__ == "__main__":
    cmd, args = (sys.argv[1] if len(sys.argv) > 1 else ""), sys.argv[2:]
    if cmd == "credits": print(credits(args))
    elif cmd == "chercher": [print(t, w, h) for t, w, h, _ in chercher(args[0])]
    elif cmd == "souscats": print("\n".join(souscats(args[0])))
    elif cmd == "apercus": apercus(args[0], args[1])
    elif cmd == "telecharger": telecharger(args[0], args[1])
    else: print(__doc__)
