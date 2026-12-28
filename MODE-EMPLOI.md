# Mode d'emploi : création hebdomadaire des vidéos ZizouAgri

Ce dépôt sert à produire et publier une vidéo animée sur l'agriculture par jour (YouTube Shorts, et TikTok à la main).
Depuis le 18 déc. 2026 (choix d'Ibou), les vidéos utilisent de **vraies photos** libres de droits (Wikimedia Commons) en plein écran avec un lent zoom,
et le texte par-dessus (Python + cairo + ffmpeg). Les anciennes illustrations dessinées ne servent plus. Langue : français, avec une **voix off française**
(voix de synthèse Piper, libre de droits) et des **sous-titres français et anglais incrustés** en bas de l'image (public de l'Ontario).

## Contenu du dépôt
- `moteur/render.py` : couleurs, polices, fond, bandeau de légende, outils de base (et la vidéo 01 d'origine).
- `moteur/bibliotheque.py` : outils de dessin réutilisables (plantes, sol, insectes, sacs, calendrier, thermomètre, échelle de pH, seau, bac à compost…),
  et les gabarits de scènes : `video(etiquette, accroche, etapes, fin)`. Les 7 vidéos de la semaine 1 (ROT, HYD, PH, COV, NPK, TRAP, COMP) servent d'exemples.
- `moteur/photos.py` : **mode photo** (à utiliser pour toutes les nouvelles vidéos) : `video_photo(etiquette, accroche, etapes, fin, photos)`.
- `photos/` : les photos (JPEG, 2560 px max) + `photos/credits.json` (auteur, licence, lien de chaque photo).
- `moteur/construire.py` : construit les vidéos d'un module de semaine (`--seulement NOM` pour une seule vidéo).
- `moteur/music.py` : musique de fond originale (aucune musique protégée).
- `moteur/voix.py` : voix off + sous-titres FR/EN incrustés (appelé par construire.py quand la semaine définit `NARRATION`).
- `moteur/installer.sh` : installe cairocffi, piper-tts, la voix fr_FR-siwis-medium et la police Montserrat.
- `moteur/recap.py` : vidéo longue YouTube (paysage, chapitres) qui réunit les Shorts d'une semaine : `videos/recap-<date>.mp4`.
- `sous-titres/` : les sous-titres de chaque vidéo en .srt (fr et en), créés automatiquement.
- `videos/` : les MP4 publiés (liens publics utilisés par YouTube).
- `semaines/AAAA-MM-JJ/semaine.py` : le code des vidéos de chaque semaine (AAAA-MM-JJ = date de la 1re vidéo).
- `calendrier.json` : calendrier de publication partagé avec la tâche quotidienne.
- `sujets-publies.md` : sujets déjà traités (ne pas répéter) et thèmes préférés.

## Étapes de la tâche du lundi
1. `sh moteur/installer.sh` (cairocffi, voix Piper, police Montserrat ; ffmpeg et Pillow sont en général déjà installés).
   La voix vient de raw.githubusercontent.com (huggingface est bloqué). Ne pas utiliser l'ancien modèle v0.0.2 de rhasspy/piper : il perd les voyelles nasales.
2. Lire `sujets-publies.md` et `calendrier.json`. La semaine à créer couvre les 7 jours qui suivent la dernière date d'un Short du calendrier (ignorer les entrées `"type": "recap"`), **en sautant le dimanche** : soit 6 Shorts.
   Règle d'Ibrahima du 27 déc. 2026 : le dimanche est réservé au récapitulatif, AUCUN Short le dimanche.
3. Choisir 6 sujets nouveaux (un par jour, sauf le dimanche), variés entre les thèmes préférés. Un sujet = une idée simple et concrète, utile au grand public,
   aux jeunes agriculteurs et aux étudiants. Vérifier chaque chiffre et chaque fait par une recherche web (de préférence des sources
   gouvernementales ou universitaires : MAAARO/Ontario, Agriculture Canada, services de vulgarisation). Pas de marques, pas de logos,
   pas de personnes réelles, aucun conseil de dose de pesticide.
4. Trouver 6 photos par vidéo (accroche, 4 étapes, fin) sur Wikimedia Commons : `python3 moteur/photos.py chercher "Category:Lettuce"`
   liste les photos d'une catégorie (la recherche plein texte de Commons est souvent « trop occupée » : passer par les catégories,
   et les sous-catégories avec `python3 moteur/photos.py souscats "Category:..."`). Regarder les aperçus (`... apercus "Category:..." planche.jpg`),
   choisir des photos nettes qui montrent vraiment l'idée de l'étape (pas de logos, pas de visages en gros plan, pas de texte dans l'image),
   puis `python3 moteur/photos.py telecharger nom-local.jpg "Titre exact sur Commons.jpg"` : la photo va dans `photos/` et son crédit dans
   `photos/credits.json`. Licences acceptées : CC0, domaine public, CC BY, CC BY-SA. Wikimedia limite fort le débit (erreurs 429) : le script attend tout seul.
   Puis écrire `semaines/<date>/semaine.py` sur ce modèle :
   ```python
   import sys, os
   sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "moteur"))
   from photos import video_photo
   MAVIDEO = video_photo("TITRE DU BANDEAU",
       ("petite ligne", "grande phrase", "Bandeau : voici pourquoi."),     # ou 4e élément : ligne verte en plus
       [("Titre court de l'étape", "Phrase d'explication courte"), ... 4 étapes ...],
       ("Ligne de fin,", "phrase de fin forte !"),
       ["accroche.jpg", "etape1.jpg", "etape2.jpg", "etape3.jpg", "etape4.jpg", "fin.jpg"])   # fichiers de photos/
   VIDEOS = {"09-nom-du-sujet": MAVIDEO, ...}   # numéros qui suivent le dernier fichier de videos/
   # Voix off + sous-titres : une entrée par scène (accroche, 4 étapes, fin), dans l'ordre.
   NARRATION = {"09-nom-du-sujet": [
       ("Texte lu par la voix.", "Sous-titre français | coupé en morceaux", "English subtitle | cut into pieces"),
       ... 6 entrées en tout ...
       ("Phrase de fin ! Abonne-toi pour une astuce agricole chaque jour !",
        "Phrase de fin ! | Abonne-toi pour une astuce agricole | chaque jour !",
        "Closing line! | Subscribe for a farming tip | every day!")]}
   ```
   Exemple complet : `semaines/2026-12-16/semaine-photos.py`. Un clip vidéo (.mp4, par ex. filmé au téléphone par Ibou) peut remplacer une photo.
   Texte gros et court. L'anglais est dans les sous-titres.
   NARRATION OBLIGATOIRE pour chaque vidéo. Texte lu court (accroche ~4 s, chaque étape ~6,5 s, fin ~4,5 s : 12 à 18 mots par étape),
   nombres en toutes lettres et « pé-ache » pour pH dans le texte lu (mais « 20 », « pH » dans les sous-titres) ;
   même nombre de morceaux « | » en français et en anglais, 45 caractères max par morceau ; traduction fidèle, anglais canadien simple.
   Exemple complet : `semaines/2026-12-16/narration-semaine-1.py`.
5. Vérifier : `python3 moteur/construire.py semaines/<date>/semaine.py --planche`, puis REGARDER chaque `planche-*.png`
   (texte coupé, photo qui ne correspond pas, détail important caché par le texte) et corriger avant de continuer.
6. Construire : `python3 moteur/construire.py semaines/<date>/semaine.py` (crée les MP4 avec voix et sous-titres dans `videos/`, et les .srt dans `sous-titres/`).
   Si « texte trop long » s'affiche, raccourcir ce texte lu et reconstruire. Les planches ne montrent pas les sous-titres : extraire une image
   par vidéo pendant une étape (`ffmpeg -ss 8 -i videos/NN.mp4 -frames:v 1 x.jpg`), la REGARDER (sous-titres lisibles, rien d'important caché).
   **Heures de sortie** (choix d'Ibrahima, 21 déc. 2026, heure de Toronto) : Shorts à 12 h, récap du dimanche à 8 h.
   Exception, période des fêtes du 24 déc. 2026 au 3 janv. 2027 inclus : TOUT à 8 h (mettre `"heure": "08:00"` sur chaque entrée de ces dates).
   Pour une sortie à 8 h, la tâche quotidienne doit passer avant 8 h (elle passait à 10 h 23 le 21 déc. 2026 ; passage à 6 h 37 proposé à Ibrahima).
   Une vidéo doit être approuvée au plus tard la veille au soir.
7. Ajouter 6 entrées (aucune un dimanche) dans `calendrier.json` avec `"statut": "a_approuver"` : date, fichier, titre (< 100 caractères, finit par « #Shorts »),
   description (2 phrases + « Abonne-toi pour une astuce agricole chaque jour ! » + une ligne « EN: » qui résume en anglais + 5 à 8 mots-clics
   + à la fin les crédits photo affichés par `python3 moteur/photos.py credits <les 6 fichiers>`, obligatoires pour les licences CC BY), tags (ajouter « farming tips »). Ajouter les sujets à `sujets-publies.md`, et ajouter les 6 textes à la fin de `TEXTES-TIKTOK.md` (même format : date — titre, fichier, bloc « Texte »).
7b. Récapitulatif (vidéo longue) — règle choisie par Ibrahima le 20 déc. 2026 : le récap d'un dimanche réunit TOUS les Shorts
   publiés depuis le récap précédent jusqu'au samedi qui le précède (pas seulement les Shorts créés ce lundi-là).
   Le lundi, APRÈS avoir créé les 6 Shorts, faire le récap du dimanche qui vient (lundi + 6 jours) :
   début = le lendemain du champ `"au"` de la dernière entrée `"type": "recap"` du calendrier ; fin = le samedi (lundi + 5 jours).
   `python3 moteur/recap.py <début> <fin> --planche`, REGARDER les images de /tmp/recap/ (titres lisibles, pas coupés), puis sans `--planche`
   (crée `videos/recap-<début>-au-<fin>.mp4`). Regarder une image extraite au milieu de la vidéo. Si le fichier dépasse 95 Mo
   (limite de téléversement 100 Mo), le réencoder plus léger (ffmpeg, -crf 26 ou plus) sous le même nom.
   S'il existe déjà une entrée recap pour ce dimanche, passer son statut à `"remplacee"` (elle ne sera pas publiée).
   Ajouter une entrée : date = ce dimanche, `"heure": "08:00"`, `"type": "recap"`, `"du"`: début, `"au"`: fin,
   fichier `recap-<début>-au-<fin>.mp4`, titre accrocheur SANS #Shorts (< 100 caractères, avec le vrai nombre d'astuces),
   description = 1 phrase qui résume + « Abonne-toi pour une astuce agricole chaque jour ! » + ligne « EN: » + les CHAPITRES affichés
   par recap.py (tels quels) + mots-clics + une ligne de crédits photo, `"statut": "a_approuver"`. Pas de texte TikTok pour le récap.
8. `git add -A && git commit && git push` (avec `-c push.negotiate=true`).
9. Envoyer à Ibrahima les 6 vidéos et le récap (SendUserFile) et le tableau date / titre / description, puis lui demander d'approuver.
10. Quand Ibrahima répond clairement oui à la publication (pour tout ou partie), passer les entrées approuvées à `"statut": "approuvee"`, pousser, et confirmer.
    Corrections demandées : modifier, reconstruire, repousser, puis redemander l'accord. Ne jamais publier soi-même : c'est la tâche quotidienne qui téléverse.
    Règle d'Ibrahima du 28 déc. 2026 : « Demande-moi avant de publier ». Un « Parfait », « OK » ou « super » ne vaut PAS accord :
    lui reposer la question clairement (quelles vidéos, quelles dates) et attendre un oui explicite avant de passer une entrée à « approuvee ».
