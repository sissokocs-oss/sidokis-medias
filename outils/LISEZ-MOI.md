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

## Charte de référence (décision de Cheick, 13 décembre 2026)
La charte de communication est **en tout point identique** à celle du Short « Qui me doit de l'argent ? Sidokis répond » (9/12, 1 192 vues) : `videos/2026-12-09-qui-me-doit.mp4` (moteur `lot_engine.py`, style ambre). Cela comprend la lumière ambre, les mots en capitales qui claquent, les cartes inclinées et l'éclair à chaque coupe. L'écran de fin reste celui d'avant : logo, phrase en italique, « OUVERTURE LE 11 JANVIER », « 30 jours d'essai gratuit, sans engagement », « sidokis.fr ». On n'y ajoute **pas** de signature « L'excellence technologique ». Cette charte ne change que si le succès redescend.
Seul écart permis : la règle de la première image (accroche posée dès 0,0 s).
Version à publier de la vidéo de référence : `2026-12-09-qui-me-doit-accroche.mp4`.

## Série « argent » (13/12/2026)
`argent_videos.py` : même moteur (`lot_engine.py`), captures neuves du garage fictif (base jetable, assistant sur téléphone 390 px × 3,
bandeau de sauvegarde masqué pour la capture seulement). Écran de fin : celui d'avant, à une ligne près : « OUVERTURE LE 11 JANVIER » devient « ESSAYEZ DÈS AUJOURD'HUI »
(décision de Cheick du 14/12 à 0 h 03, #70). Limite : la police italique d'origine (Fraunces) manque dans le conteneur ; la phrase
en italique utilise Gelasio Italic, très proche.
`2026-12-14-combien-ce-mois.mp4` : « Combien j'ai facturé ce mois-ci ? » puis « Et qui n'a pas payé ? ». Contrôle 0,0 s : OK (97 %).
`2026-12-16-trois-fois-sans-frais.mp4` : paiement en 3 fois sans frais (échéancier de la facture). `2026-12-20-fini-pas-facture.mp4` :
« À facturer » (OR terminés sans facture) puis garde-fou « aucun devis accepté ». Contrôle 0,0 s : OK pour les trois.
`2026-12-14-lancement-ouvre-en-avance.mp4` : annonce du lancement anticipé (décision de Cheick du 14/12) : « SIDOKIS OUVRE EN AVANCE », assistant, mécanicien, client, « 30 JOURS OFFERTS ». Contrôle 0,0 s : OK (98 %).
