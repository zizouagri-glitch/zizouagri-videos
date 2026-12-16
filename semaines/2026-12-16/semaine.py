# Semaine 1 (16 au 23 décembre 2026) : les vidéos sont définies dans moteur/bibliotheque.py comme exemples.
# Voix off + sous-titres FR/EN : narration-semaine-1.py (la 01 a sa propre construction dans render.py).
import sys, os, importlib.util
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI, "..", "..", "moteur"))
from bibliotheque import *
VIDEOS = {"02-rotation-des-cultures": ROT, "03-laitue-hydroponie": HYD, "04-ph-du-sol": PH, "05-plantes-de-couverture": COV,
          "06-engrais-npk": NPK, "07-piege-jaune": TRAP, "08-compost": COMP}
_spec = importlib.util.spec_from_file_location("narr", os.path.join(ICI, "narration-semaine-1.py"))
_n = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_n)
NARRATION = {dst[:-4]: [s[2:] for s in scenes] for _, dst, scenes in _n.N}
