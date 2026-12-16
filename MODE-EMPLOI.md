# Mode d'emploi : création hebdomadaire des vidéos ZizouAgri

Ce dépôt sert à produire et publier une vidéo animée sur l'agriculture par jour (YouTube Shorts, et TikTok à la main).
Les vidéos sont dessinées en code (Python + cairo + ffmpeg), sans tournage. Langue : français, avec sous-titres anglais (public de l'Ontario).

## Contenu du dépôt
- `moteur/render.py` : couleurs, polices, fond, bandeau de légende, outils de base (et la vidéo 01 d'origine).
- `moteur/bibliotheque.py` : outils de dessin réutilisables (plantes, sol, insectes, sacs, calendrier, thermomètre, échelle de pH, seau, bac à compost…),
  et les gabarits de scènes : `video(etiquette, accroche, etapes, fin)`. Les 7 vidéos de la semaine 1 (ROT, HYD, PH, COV, NPK, TRAP, COMP) servent d'exemples.
- `moteur/construire.py` : construit les vidéos d'un module de semaine.
- `moteur/music.py` : musique de fond originale (aucune musique protégée).
- `videos/` : les MP4 publiés (liens publics utilisés par YouTube).
- `semaines/AAAA-MM-JJ/semaine.py` : le code des vidéos de chaque semaine (AAAA-MM-JJ = date de la 1re vidéo).
- `calendrier.json` : calendrier de publication partagé avec la tâche quotidienne.
- `sujets-publies.md` : sujets déjà traités (ne pas répéter) et thèmes préférés.

## Étapes de la tâche du lundi
1. `pip install --break-system-packages cairocffi` si nécessaire (ffmpeg et Pillow sont en général déjà installés).
2. Lire `sujets-publies.md` et `calendrier.json`. La semaine à créer couvre les 7 jours qui suivent la dernière date du calendrier.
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
       ("Ligne de fin,", "phrase de fin forte !"),
       en={"hook": "English line for the hook", "steps": ["Step 1 in English", "...", "...", "..."], "cta": "Strong English closing line!"})
   VIDEOS = {"09-nom-du-sujet": MAVIDEO, ...}   # numéros qui suivent le dernier fichier de videos/
   ```
   Règles de mise en page (format 1080x1920) : l'illustration d'une étape reste entre y=380 et y=1180 ;
   celle de l'accroche entre y=380 et y=1000 (le texte commence à y=1040). Garder x entre 60 et 1020.
   Texte gros et court. Sous-titres anglais OBLIGATOIRES (paramètre en=...) : courts, une ligne si possible, traduction fidèle du français. Réutiliser au maximum les fonctions de `bibliotheque.py`, et en ajouter de nouvelles au besoin.
5. Vérifier : `python3 moteur/construire.py semaines/<date>/semaine.py --planche`, puis REGARDER chaque `planche-*.png`
   (chevauchements, texte coupé, dessin illisible) et corriger avant de continuer. Regarder aussi 1 ou 2 images au milieu des animations.
6. Construire : `python3 moteur/construire.py semaines/<date>/semaine.py` (crée les MP4 dans `videos/`).
7. Ajouter 7 entrées dans `calendrier.json` avec `"statut": "a_approuver"` : date, fichier, titre (< 100 caractères, finit par « #Shorts »),
   description (2 phrases + « Abonne-toi pour une astuce agricole chaque jour ! » + une ligne « EN: » qui résume en anglais + 5 à 8 mots-clics), tags (ajouter « farming tips »). Ajouter les sujets à `sujets-publies.md`, et ajouter les 7 textes à la fin de `TEXTES-TIKTOK.md` (même format : date — titre, fichier, bloc « Texte »).
8. `git add -A && git commit && git push` (avec `-c push.negotiate=true`).
9. Envoyer à Ibrahima les 7 vidéos (SendUserFile) et le tableau date / titre / description, puis lui demander d'approuver.
10. Quand Ibrahima répond oui (pour tout ou partie), passer les entrées approuvées à `"statut": "approuvee"`, pousser, et confirmer.
    Corrections demandées : modifier, reconstruire, repousser, puis redemander l'accord. Ne jamais publier soi-même : c'est la tâche quotidienne qui téléverse.
