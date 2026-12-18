# Semaine 1 en mode photo (18 déc. 2026, demande d'Ibou : vraies photos à la place des illustrations).
# Vidéos 03 à 08 (pas encore publiées) ; 01 et 02 sont déjà sur YouTube et restent dessinées.
# Mêmes textes, même voix off et mêmes sous-titres qu'avant (narration-semaine-1.py).
# Construire : python3 moteur/construire.py semaines/2026-12-16/semaine-photos.py
import sys, os, importlib.util
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI, "..", "..", "moteur"))
from photos import video_photo

VIDEOS = {
 "03-laitue-hydroponie": video_photo("LAITUE EN HYDROPONIE",
    ("De la laitue fraîche…", "sans terre ?!", "Voici comment ça marche.", "Oui, avec l'hydroponie."),
    [("Les racines baignent dans l'eau", "Une eau qui contient tous les nutriments dissous"),
     ("Une pompe fait circuler l'eau", "Les racines reçoivent eau, nutriments et oxygène"),
     ("Surveille le pH et l'EC", "pH autour de 5,5 à 6,5 ; l'EC indique la quantité d'engrais"),
     ("Récolte en 4 à 6 semaines", "Après la transplantation, selon la variété")],
    ("Pas de terre,", "mais plein de saveur !"),
    ["hydro-accroche.jpg", "hydro-racines.jpg", "hydro-nft.jpg", "hydro-ph-metre.jpg", "hydro-recolte.jpg", "hydro-laitues.jpg"]),
 "04-ph-du-sol": video_photo("LE pH DU SOL",
    ("Ton engrais peut être", "gaspillé…", "Voici pourquoi.", "à cause du pH du sol !"),
    [("Le pH mesure l'acidité du sol", "Sous 7 : acide. 7 : neutre. Au-dessus de 7 : basique"),
     ("La plupart des cultures aiment 6 à 7", "C'est là que les nutriments sont le plus disponibles"),
     ("Sol trop acide ? Ajoute de la chaux", "La chaux agricole fait remonter le pH"),
     ("Mesure-le avec une analyse de sol", "Environ tous les 3 ans, au même endroit")],
    ("Le bon pH,", "un engrais mieux utilisé !"),
    ["ph-engrais-champ.jpg", "ph-metre.jpg", "ph-potager.jpg", "ph-chaux.jpg", "ph-prelevement.jpg", "ph-arrosage.jpg"]),
 "05-plantes-de-couverture": video_photo("PLANTES DE COUVERTURE",
    ("Un sol nu sous la pluie…", "c'est un sol qui s'en va !", "Solution : les plantes de couverture."),
    [("Elles protègent contre l'érosion", "Feuilles et racines retiennent la terre contre la pluie et le vent"),
     ("Elles nourrissent le sol", "Plus de matière organique, et de l'azote avec les légumineuses"),
     ("Elles étouffent les mauvaises herbes", "Elles prennent la place et la lumière"),
     ("Exemples à essayer", "Seigle d'automne, trèfle rouge, radis fourrager")],
    ("Ne laisse jamais", "ton sol tout nu !"),
    ["couv-erosion.jpg", "couv-ray-grass.jpg", "couv-vesce.jpg", "couv-radis.jpg", "couv-champ.jpg", "couv-sol-mains.jpg"]),
 "06-engrais-npk": video_photo("N-P-K : L'ENGRAIS",
    ("Sur chaque sac d'engrais…", "3 chiffres.", "On décode ça ensemble.", "Mais ils veulent dire quoi ?"),
    [("1er chiffre : N, l'azote", "Pour les feuilles et la croissance"),
     ("2e chiffre : P, le phosphore", "Pour les racines et l'énergie de la plante"),
     ("3e chiffre : K, le potassium", "Pour la résistance : eau, maladies, froid"),
     ("Ce sont des % du poids du sac", "20 kg de 10-10-10 = 2 kg d'azote (P et K exprimés en P2O5 et K2O)")],
    ("Lis l'étiquette,", "nourris mieux tes plantes !"),
    ["npk-sac.jpg", "npk-feuilles.jpg", "hydro-racines.jpg", "npk-ble.jpg", "npk-granules.jpg", "pousse-sol.jpg"]),
 "07-piege-jaune": video_photo("LE PIÈGE JAUNE",
    ("Pourquoi ce carton jaune", "attrape autant d'insectes ?", "Voici le secret du piège jaune."),
    [("Le jaune attire les insectes", "Pucerons ailés, aleurodes, thrips, petites mouches…"),
     ("Ils restent collés", "Le carton est couvert d'une colle qui ne sèche pas"),
     ("C'est un outil de dépistage", "Compte les insectes chaque semaine pour savoir quand agir"),
     ("Place-le juste au-dessus des plantes", "Et remonte-le à mesure qu'elles poussent")],
    ("Un carton jaune,", "un œil sur tes ravageurs !"),
    ["piege-plein.jpg", "piege-aleurode.jpg", "piege-cicadelles.jpg", "piege-moucherons.jpg", "piege-jardin.jpg", "piege-pucerons.jpg"]),
 "08-compost": video_photo("LE COMPOST",
    ("Tes épluchures à la poubelle ?", "C'est de l'engrais gratuit !", "Fais ton compost en 4 étapes."),
    [("Mélange vert et brun", "Vert = riche en azote. Brun = riche en carbone"),
     ("Garde-le humide", "Comme une éponge essorée"),
     ("Retourne-le pour l'aérer", "Les microbes travaillent : le tas peut dépasser 55 °C"),
     ("Prêt en quelques mois", "Brun foncé, friable, il sent la terre")],
    ("Moins de déchets,", "plus de fertilité !"),
    ["compost-epluchures.jpg", "compost-bac-vert-brun.jpg", "compost-humide-vers.jpg", "compost-retourner.jpg", "compost-mur.jpg", "pousse-sol.jpg"]),
}

_spec = importlib.util.spec_from_file_location("narr", os.path.join(ICI, "narration-semaine-1.py"))
_n = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_n)
NARRATION = {dst[:-4]: [s[2:] for s in scenes] for _, dst, scenes in _n.N if dst[:-4] in VIDEOS}
