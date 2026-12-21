"""Récapitulatif YouTube (vidéo longue, format paysage 1920x1080) : réunit les Shorts d'une période (3 à 15 Shorts) en une vidéo à chapitres.

Usage :
  python3 moteur/recap.py 2026-12-16 2026-12-23            # Shorts du calendrier entre ces deux dates (incluses)
  python3 moteur/recap.py 2026-12-16 2026-12-23 --planche  # images de contrôle seulement (dans /tmp/recap/)
Crée videos/recap-<date début>-au-<date fin>.mp4 et affiche les chapitres à mettre dans la description YouTube.
L'introduction et la fin ont une voix off française et leur texte en français + anglais.
"""
import sys, os, json, subprocess, wave, math, shutil
ICI = os.path.dirname(os.path.abspath(__file__)); RACINE = os.path.dirname(ICI)
sys.path.insert(0, ICI)
import cairocffi as cairo
import render as R

W, H = 1920, 1080
TMP = "/tmp/recap"
NOMBRES = {2: "deux", 3: "trois", 4: "quatre", 5: "cinq", 6: "six", 7: "sept", 8: "huit", 9: "neuf", 10: "dix",
           11: "onze", 12: "douze", 13: "treize", 14: "quatorze", 15: "quinze"}

def fond(c):
    c.set_source_rgb(*R.CREAM); c.paint()
    for i, (col, yb, amp) in enumerate([(R.LG, 960, 30), (R.G, 1010, 22)]):
        c.set_source_rgba(*col, 0.35 + 0.25 * i)
        c.move_to(0, H); c.line_to(0, yb)
        for x in range(0, W + 1, 20): c.line_to(x, yb - amp * math.sin(x / 300 + i * 2))
        c.line_to(W, H); c.close_path(); c.fill()

def pastille(c, s, cx, y, size, fond_col, txt_col):
    R.font(c, size); e = c.text_extents(s); w = e.x_advance + size * 1.6; h = size * 1.9
    R.rr(c, cx - w / 2, y, w, h, h / 2); c.set_source_rgb(*fond_col); c.fill()
    R.text_c(c, s, cx, y + h * 0.68, size, txt_col)

def bloc(c, s, cx, y, size, col, maxw, bold=True, italic=False, lh=1.2):
    lignes = R.wrap(c, s, size, maxw, bold)
    for i, l in enumerate(lignes):
        if italic:
            c.select_font_face(R.FONT, cairo.FONT_SLANT_ITALIC, cairo.FONT_WEIGHT_NORMAL); c.set_font_size(size)
            e = c.text_extents(l); c.set_source_rgb(*col); c.move_to(cx - e.width / 2 - e.x_bearing, y + i * size * lh); c.show_text(l)
        else:
            R.text_c(c, l, cx, y + i * size * lh, size, col, bold=bold)
    return y + len(lignes) * size * lh

def image(path, dessin):
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s); fond(c); dessin(c); s.write_to_png(path)

def carte(path, haut, titre, sous_titre_en, bas):
    def d(c):
        pastille(c, "ZIZOUAGRI", W / 2, 150, 40, R.DG, R.WHITE)
        y = bloc(c, haut, W / 2, 330, 52, R.BR, 1500, bold=False)
        y = bloc(c, titre, W / 2, y + 60, 96, R.DG, 1600)
        y = bloc(c, sous_titre_en, W / 2, y + 10, 48, (0.10, 0.40, 0.60), 1500, italic=True)
        if bas: bloc(c, bas, W / 2, y + 70, 44, R.G, 1600)
    image(path, d)

def panneau(path, n, total, titre):
    def d(c):
        cx = 590
        pastille(c, "ZIZOUAGRI", cx, 120, 34, R.DG, R.WHITE)
        pastille(c, f"Astuce {n} / {total}", cx, 260, 44, R.Y, R.DG)
        bloc(c, titre, cx, 480, 76, R.DG, 960)
        # cadre derrière la vidéo verticale
        R.rr(c, 1192 - 14, 0, 608 + 28, H, 0); c.set_source_rgb(*R.DG); c.fill()
    image(path, d)

def voix(texte, out):
    from piper import PiperVoice, SynthesisConfig
    v = PiperVoice.load(os.environ.get("VOICE", os.path.expanduser("~/.local/share/piper/fr_FR-siwis-medium.onnx")))
    with wave.open(out, "wb") as f: v.synthesize_wav(texte, f, syn_config=SynthesisConfig(length_scale=0.95))
    with wave.open(out) as f: return f.getnframes() / f.getframerate()

ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", "-r", "30",
       "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-ac", "2"]

def segment_carte(png, texte, duree_min, out, graine):
    L = voix(texte, out + ".wav"); D = max(duree_min, L + 1.2)
    subprocess.run([sys.executable, os.path.join(ICI, "music.py"), out + ".music.wav", str(D), str(graine)], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", "30", "-t", f"{D:.2f}", "-i", png,
                    "-i", out + ".music.wav", "-i", out + ".wav", "-filter_complex",
                    "[1:a]volume=0.25[m];[2:a]aresample=44100,adelay=500:all=1,volume=1.25[v];"
                    "[m][v]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95[a];"
                    "[0:v]fade=in:st=0:d=0.4,format=yuv420p[vv]",
                    "-map", "[vv]", "-map", "[a]", "-t", f"{D:.2f}", *ENC, out], check=True)
    return D

def duree(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                                capture_output=True, text=True, check=True).stdout)

def hms(t):
    t = int(t); return f"{t // 60}:{t % 60:02d}"

def main():
    d1, d2 = sys.argv[1], sys.argv[2]; planche = "--planche" in sys.argv
    cal = json.load(open(os.path.join(RACINE, "calendrier.json")))
    shorts = [p for p in cal["publications"] if d1 <= p["date"] <= d2 and p.get("type", "short") == "short"]
    n = len(shorts); assert n >= 3, "il faut au moins 3 Shorts"
    shutil.rmtree(TMP, ignore_errors=True); os.makedirs(TMP)
    titres = [p["titre"].replace("#Shorts", "").strip() for p in shorts]
    carte(f"{TMP}/intro.png", "Récap de la semaine", f"{n} astuces agricoles en quelques minutes",
          f"{n} farming tips in a few minutes", None)
    carte(f"{TMP}/fin.png", "Merci d'avoir regardé !", "Abonne-toi pour une astuce agricole chaque jour !",
          "Subscribe for a farming tip every day!", f"Une nouvelle astuce en Short chaque jour à {int(cal.get('heure_sortie', '18:00')[:2])} h")
    for i, t in enumerate(titres, 1): panneau(f"{TMP}/p{i}.png", i, n, t)
    if planche: print("planches dans", TMP); return
    segs, chap, t = [], [], 0.0
    nb = NOMBRES.get(n, str(n))
    D = segment_carte(f"{TMP}/intro.png", f"Voici les {nb} astuces agricoles de la semaine, en quelques minutes. C'est parti !", 5, f"{TMP}/s0.mp4", 1)
    segs.append(f"{TMP}/s0.mp4"); chap.append((0, "Introduction")); t += D
    for i, p in enumerate(shorts, 1):
        src = os.path.join(RACINE, "videos", p["fichier"]); out = f"{TMP}/s{i}.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", "30", "-i", f"{TMP}/p{i}.png", "-i", src,
                        "-filter_complex", "[1:v]scale=608:1080,setsar=1[s];[0:v][s]overlay=1192:0:shortest=1,format=yuv420p[vv];[1:a]aresample=44100[a]",
                        "-map", "[vv]", "-map", "[a]", *ENC, out], check=True)
        segs.append(out); chap.append((t, titres[i - 1])); t += duree(out)
    D = segment_carte(f"{TMP}/fin.png", "Merci d'avoir regardé ! Abonne-toi pour une astuce agricole chaque jour !", 6, f"{TMP}/sfin.mp4", 2)
    segs.append(f"{TMP}/sfin.mp4"); chap.append((t, "Fin")); t += D
    with open(f"{TMP}/liste.txt", "w") as f:
        for s in segs: f.write(f"file '{s}'\n")
    out = os.path.join(RACINE, "videos", f"recap-{d1}-au-{d2}.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{TMP}/liste.txt",
                    "-c", "copy", "-movflags", "+faststart", out], check=True)
    print("vidéo", out, f"{t:.1f} s")
    print("CHAPITRES :"); print("\n".join(f"{hms(a)} {b}" for a, b in chap))

if __name__ == "__main__":
    main()
