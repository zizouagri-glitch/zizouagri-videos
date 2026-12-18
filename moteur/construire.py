"""Construit les vidéos d'une semaine.

Usage :
  python3 moteur/construire.py semaines/2026-12-24/semaine.py --planche   # images de contrôle seulement
  python3 moteur/construire.py semaines/2026-12-24/semaine.py             # vidéos finales dans videos/
  python3 moteur/construire.py semaines/2026-12-24/semaine.py --seulement 09-nom   # une seule vidéo

Le module de la semaine doit définir VIDEOS = {"NN-nom-de-fichier": scenes, ...}
(scenes = résultat de video(...) de bibliotheque.py, SANS le paramètre en=).
Il doit aussi définir NARRATION = {"NN-nom-de-fichier": [(texte_lu, sous_titres_fr, sous_titres_en), ...]}
(une entrée par scène) : voix off française + sous-titres FR/EN incrustés, voir voix.py.
Les sous-titres sont aussi écrits en .srt dans sous-titres/.
"""
import sys, os, importlib.util, subprocess, shutil
ICI = os.path.dirname(os.path.abspath(__file__)); RACINE = os.path.dirname(ICI)
sys.path.insert(0, ICI)
import bibliotheque as B

def charger(path):
    spec = importlib.util.spec_from_file_location("semaine", path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

def main():
    path = sys.argv[1]; planche = "--planche" in sys.argv
    sem = charger(path); dossier = os.path.dirname(os.path.abspath(path))
    seul = sys.argv[sys.argv.index("--seulement") + 1] if "--seulement" in sys.argv else None
    for i, (nom, scenes) in enumerate(sem.VIDEOS.items()):
        if seul and nom != seul: continue
        if planche:
            B.contact_sheet(scenes, os.path.join(dossier, f"planche-{nom}.png")); print("planche", nom); continue
        work = f"/tmp/rendu/{nom}"; shutil.rmtree(work, ignore_errors=True)
        lst, D = B.render_scenes(scenes, work)
        subprocess.run([sys.executable, os.path.join(ICI, "music.py"), f"{work}/music.wav", str(D), str(abs(hash(nom)) % 9)], check=True)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", f"{work}/silent.mp4"], check=True)
        out = os.path.join(os.environ.get("SORTIE", os.path.join(RACINE, "videos")), f"{nom}.mp4"); tmp = out + ".part.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{work}/silent.mp4", "-i", f"{work}/music.wav", "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", tmp], check=True)
        narr = getattr(sem, "NARRATION", {}).get(nom)
        if narr:
            import voix
            voix.ajouter_voix(tmp, [d for _, _, d in scenes], narr, out, os.path.join(RACINE, "sous-titres"), work)
            os.remove(tmp)
        else:
            print("ATTENTION : pas de NARRATION pour", nom, "(vidéo sans voix ni sous-titres)")
            os.replace(tmp, out)
        print("vidéo", out, D, "s")

if __name__ == "__main__":
    main()
