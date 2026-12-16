# Semaine 1 (17 au 23 décembre 2026) : les vidéos sont définies dans moteur/bibliotheque.py comme exemples.
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "moteur"))
from bibliotheque import *
VIDEOS = {"02-rotation-des-cultures": ROT, "03-laitue-hydroponie": HYD, "04-ph-du-sol": PH, "05-plantes-de-couverture": COV,
          "06-engrais-npk": NPK, "07-piege-jaune": TRAP, "08-compost": COMP}
