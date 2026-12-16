# Mode d'emploi : création hebdomadaire des vidéos ZizouAgri

Ce dépôt sert à produire et publier une vidéo animée sur l'agriculture par jour (YouTube Shorts, et TikTok à la main).
Les vidéos sont dessinées en code (Python + cairo + ffmpeg), sans tournage. Langue : français, avec une **voix off française**
(voix de synthèse Piper, libre de droits) et des **sous-titres français et anglais incrustés** en bas de l'image (public de l'Ontario).

## Contenu du dépôt
- `moteur/render.py` : couleurs, polices, fond, bandeau de légende, outils de base (et la vidéo 01 d'origine).
- `moteur/bibliotheque.py` : outils de dessin réutilisables (plantes, sol, insectes, sacs, calendrier, thermomètre, échelle de pH, seau, bac à compost…),
  et les gabarits de scènes : `video(etiquette, accroche, etapes, fin)`. Les 7 vidéos de la semaine 1 (ROT, HYD, PH, COV, NPK, TRAP, COMP) servent d'exemples.
- `moteur/construire.py` : construit les vidéos d'un module de semaine.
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
2. Lire `sujets-publies.md` et `calendrier.json`. La semaine à créer couvre les 7 jours qui suivent la dernière date d'un Short du calendrier (ignorer les entrées `"type": "recap"`).
3. Choisir 7 sujets nouveaux, variés entre les thèmes préférés. Un sujet = une idée simple et concrète, utile au grand public,
   aux jeunes agriculteurs et aux étudiants. Vérifier chaque chiffre et chaque fait par une recherche web (de préférence des sources
   gouvernementales ou universitaires : MAAARO/Ontario, Agriculture Canada, services de vulgarisation). Pas de marques, pas de logos,
   pas de personnes réelles, aucun conseil de dose de pesticide.
4. Écrire `semaines/<date>/semaine.py` sur ce modèle :
   ```python
   import sys, os
   sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "moteur"))
   from bibliotheque import *
   def mon_accroche(c, t): ...      # illustration animée, t = temps de la scène en secondes
   def etape1(c, t): ...
   MAVIDEO = video("TITRE DU BANDEAU",
       (mon_accroche, "petite ligne", "grande phrase", "ligne verte ou None", "Bandeau : voici pourquoi."),
       [(etape1, "Titre court de l'étape", "Phrase d'explication courte"), ... 4 étapes ...],
       ("Ligne de fin,", "phrase de fin forte !"))
   VIDEOS = {"09-nom-du-sujet": MAVIDEO, ...}   # numéros qui suivent le dernier fichier de videos/
   # Voix off + sous-titres : une entrée par scène (accroche, 4 étapes, fin), dans l'ordre.
   NARRATION = {"09-nom-du-sujet": [
       ("Texte lu par la voix.", "Sous-titre français | coupé en morceaux", "English subtitle | cut into pieces"),
       ... 6 entrées en tout ...
       ("Phrase de fin ! Abonne-toi pour une astuce agricole chaque jour !",
        "Phrase de fin ! | Abonne-toi pour une astuce agricole | chaque jour !",
        "Closing line! | Subscribe for a farming tip | every day!")]}
   ```
   Règles de mise en page (format 1080x1920) : l'illustration d'une étape reste entre y=380 et y=1180 ;
   celle de l'accroche entre y=380 et y=1000 (le texte commence à y=1040). Garder x entre 60 et 1020.
   Texte gros et court. Ne plus passer `en=` à `video(...)` (il est ignoré) : l'anglais est dans les sous-titres.
   NARRATION OBLIGATOIRE pour chaque vidéo. Texte lu court (accroche ~4 s, chaque étape ~6,5 s, fin ~4,5 s : 12 à 18 mots par étape),
   nombres en toutes lettres et « pé-ache » pour pH dans le texte lu (mais « 20 », « pH » dans les sous-titres) ;
   même nombre de morceaux « | » en français et en anglais, 45 caractères max par morceau ; traduction fidèle, anglais canadien simple.
   Exemple complet : `semaines/2026-12-16/narration-semaine-1.py`. Réutiliser au maximum les fonctions de `bibliotheque.py`, et en ajouter de nouvelles au besoin.
5. Vérifier : `python3 moteur/construire.py semaines/<date>/semaine.py --planche`, puis REGARDER chaque `planche-*.png`
   (chevauchements, texte coupé, dessin illisible) et corriger avant de continuer. Regarder aussi 1 ou 2 images au milieu des animations.
6. Construire : `python3 moteur/construire.py semaines/<date>/semaine.py` (crée les MP4 avec voix et sous-titres dans `videos/`, et les .srt dans `sous-titres/`).
   Si « texte trop long » s'affiche, raccourcir ce texte lu et reconstruire. Les planches ne montrent pas les sous-titres : extraire une image
   par vidéo pendant une étape (`ffmpeg -ss 8 -i videos/NN.mp4 -frames:v 1 x.jpg`), la REGARDER (sous-titres lisibles, rien d'important caché).
7. Ajouter 7 entrées dans `calendrier.json` avec `"statut": "a_approuver"` : date, fichier, titre (< 100 caractères, finit par « #Shorts »),
   description (2 phrases + « Abonne-toi pour une astuce agricole chaque jour ! » + une ligne « EN: » qui résume en anglais + 5 à 8 mots-clics), tags (ajouter « farming tips »). Ajouter les sujets à `sujets-publies.md`, et ajouter les 7 textes à la fin de `TEXTES-TIKTOK.md` (même format : date — titre, fichier, bloc « Texte »).
7b. Récapitulatif (vidéo longue) : `python3 moteur/recap.py <date du 1er Short> <date du 7e Short> --planche`, REGARDER les images
   de /tmp/recap/ (titres lisibles, pas coupés), puis sans `--planche`. Regarder une image extraite au milieu de la vidéo.
   Ajouter une entrée au calendrier : date = le premier dimanche APRÈS le dernier Short de la semaine, `"heure": "12:00"`,
   `"type": "recap"`, fichier `recap-<date>.mp4`, titre accrocheur SANS #Shorts (< 100 caractères), description = 1 phrase qui résume
   + « Abonne-toi pour une astuce agricole chaque jour ! » + ligne « EN: » + les CHAPITRES affichés par recap.py (tels quels) + mots-clics,
   `"statut": "a_approuver"`. Pas de texte TikTok pour le récap (trop long pour TikTok).
8. `git add -A && git commit && git push` (avec `-c push.negotiate=true`).
9. Envoyer à Ibrahima les 7 vidéos (SendUserFile) et le tableau date / titre / description, puis lui demander d'approuver.
10. Quand Ibrahima répond oui (pour tout ou partie), passer les entrées approuvées à `"statut": "approuvee"`, pousser, et confirmer.
    Corrections demandées : modifier, reconstruire, repousser, puis redemander l'accord. Ne jamais publier soi-même : c'est la tâche quotidienne qui téléverse.
