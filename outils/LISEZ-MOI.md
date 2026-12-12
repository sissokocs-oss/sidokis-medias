# Outils vidéo Sidokis

## Règle de la première image (Cheick, 12 décembre 2026, obligatoire)
La première image (0,0 s) de toute vidéo publiée doit montrer l'**accroche entière**, lisible.
Facebook, Instagram et YouTube s'en servent comme vignette, et c'est la seconde où le spectateur décide de rester.

Avant toute programmation :
1. `python3 outils/verif_premiere_image.py videos/<fichier>.mp4` doit afficher `OK` ;
2. on extrait **et on regarde** la première image : `ffmpeg -i videos/<fichier>.mp4 -frames:v 1 f0.jpg`.

Une vidéo en ÉCHEC ne se programme pas. On la corrige d'abord : soit en la faisant démarrer au moment où l'accroche est posée (`ffmpeg -ss <s> -i … -c:v libx264 -crf 18 …`, nom suffixé `-accroche`), soit en refaisant son rendu.

## Moteur
`lot_engine.py` et `lot_videos.py` (charte ambre) : la première scène est rendue « posée » dès 0,0 s (correctif du 12/12).
Les vidéos au style crème (`2026-12-b1-*`) respectent déjà la règle.

## Fichiers à ne JAMAIS réutiliser (première image vide, déjà publiés)
2026-12-03-ep1-par-quoi-commencer, 2026-12-08-ep2-quels-devis-relancer, 2026-12-09-qui-me-doit, 2026-12-10-demo-piece-oubliee,
2026-12-11-devis-sans-reponse, 2026-12-12-mecanicien-telephone, 2026-12-13-passeport, 2026-12-14-chiffrage, 2026-12-15-piece-posee,
2026-12-sidokis-carnet-de-sante, 2026-12-sidokis-qui-me-doit-v2, 2026-12-sidokis-suivi-en-direct.
Utiliser à la place leur version `-accroche` quand elle existe.
