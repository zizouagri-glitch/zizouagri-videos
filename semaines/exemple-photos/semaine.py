# Exemple du mode photo (18 déc. 2026, demande d'Ibou) : la vidéo compost refaite avec de vraies photos.
# Même texte, même voix off et mêmes sous-titres que 08-compost de la semaine 1.
# Construire : SORTIE=/tmp/sortie python3 moteur/construire.py semaines/exemple-photos/semaine.py
import sys, os, importlib.util
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI, "..", "..", "moteur"))
from photos import video_photo

VIDEOS = {"08-compost-photos": video_photo("LE COMPOST",
    hook=("Tes épluchures à la poubelle ?", "C'est de l'engrais gratuit !", "Fais ton compost en 4 étapes."),
    steps=[("Mélange vert et brun", "Vert = riche en azote. Brun = riche en carbone"),
           ("Garde-le humide", "Comme une éponge essorée"),
           ("Retourne-le pour l'aérer", "Les microbes travaillent : le tas peut dépasser 55 °C"),
           ("Prêt en quelques mois", "Brun foncé, friable, il sent la terre")],
    cta=("Moins de déchets,", "plus de fertilité !"),
    photos=["compost-epluchures.jpg", "compost-bac-vert-brun.jpg", "compost-humide-vers.jpg",
            "compost-retourner.jpg", "compost-mur.jpg", "pousse-sol.jpg"])}

_spec = importlib.util.spec_from_file_location("narr", os.path.join(ICI, "..", "2026-12-16", "narration-semaine-1.py"))
_n = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_n)
NARRATION = {"08-compost-photos": [s[2:] for _, dst, scenes in _n.N if dst == "08-compost.mp4" for s in scenes]}
