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

## Revue de la réserve après l'ouverture (17/12/2026, consigne de Cheick : « Plus de 11 janvier. On a ouvert cette semaine ! »)
Contrôle de l'écran de fin et du son de chaque vidéo de `videos/` (planche des fins : 36 fichiers).
**Ne JAMAIS publier telles quelles** (fin non conforme à D-096) :
- « Ouverture le 11 janvier » : 2026-12-03-ep1-par-quoi-commencer, 2026-12-08-ep2-quels-devis-relancer, 2026-12-09-qui-me-doit(-accroche),
  2026-12-10-demo-piece-oubliee, 2026-12-11-devis-sans-reponse, 2026-12-12-mecanicien-telephone(-accroche), 2026-12-13-passeport,
  2026-12-13-piece-posee-v3, 2026-12-14-chiffrage, 2026-12-15-passeport-plan-fixe, 2026-12-15-piece-posee(-accroche),
  tous les 2026-12-b1-*, tous les 2026-12-sidokis-* ;
- « Garages pilotes : gratuit jusqu'au 15 janvier » : 2026-11-29-qui-me-doit-de-l-argent ;
- « Votre premier mois est offert » : 2026-12-14-film-sidokis-ouvre-ses-portes (prendre la version -final).
**Muettes (−91 dB)** : tous les 2026-12-b1-* et 2026-12-sidokis-* ; à ne plus publier sans son.
**Utilisables** : 2026-12-14-combien-ce-mois, 2026-12-14-film-sidokis-ouvre-ses-portes-final, 2026-12-14-lancement-ouvre-en-avance,
2026-12-15-lancement-suite-22s-final, 2026-12-16-trois-fois-sans-frais, 2026-12-20-fini-pas-facture, 2026-12-18-plaquettes-courte,
2026-12-19-pieces-manquantes-courte. Réserve : les fins ambre disent « 30 jours d'essai gratuit, sans engagement » (pas mot pour mot
« 30 jours gratuits, sans engagement ») ; à aligner au prochain rendu.
Correction type : `outils/version_courte.py source sortie musique.wav t_accroche t_ecran2 t_ecran3 t_fin` (style crème : 9,7 s,
mouvement, musique originale de `outils/film/musique3.py`, fin corrigée). Limite : seul l'écran de fin et le son ont été revus ici ;
une mention en cours de vidéo doit se vérifier sur une planche complète avant toute programmation.
La phrase de la « Charte de référence » qui garde « OUVERTURE LE 11 JANVIER » à l'écran de fin est PÉRIMÉE (D-096).

## Diaporama photo TikTok (décision de Cheick du 20/12/2026 au soir, #70)
Constat du 20/12 : sur TikTok, les deux seules publications au-dessus de 4 s de visionnage moyen sont des diaporamas photo
(4,4 s et 5,0 s) ; aucune des 11 vidéos ne dépasse 3,2 s. Essai : un diaporama à la place d'une vidéo, sur un sujet absent de la semaine.
`images/diaporama-2026-12-23-devis-accepte/` : « Le client accepte le devis sur son téléphone », 6 images 1080 × 1920 (charte ambre,
captures neuves du garage fictif, base jetable). Captures : `outils/diaporama/devis_accepte_captures.py <dossier>` (serveur
127.0.0.1, mot de passe tiré au hasard, jamais écrit) ; images : `outils/diaporama/devis_accepte_slides.py` (chemins du passage à adapter).
Fin : « 30 JOURS GRATUITS, SANS ENGAGEMENT » (D-096), aucune date.

`images/diaporama-2026-12-24-a-facturer/` (21/12, proposé, à valider par Cheick) : « Travail terminé, argent pas encaissé ? », 4 images,
page « À facturer » réelle puis facture créée par « Facturer » (devis accepté au préalable, garage et identité fictifs). Outils :
`outils/diaporama/a_facturer_captures.py <dossier>` puis `outils/diaporama/a_facturer_slides.py <captures> <sortie>`.

## Signature fixe (décision de Cheick du 20/12/2026, D-112 (4))
« Plus simple au quotidien. Plus d'argent en fin de mois. » à la fin de chaque nouvelle vidéo et de chaque nouveau visuel.
`outils/fin_signature_ambre.py source sortie t_coupe_fin` la pose sur une vidéo ambre « ESSAYEZ DÈS AUJOURD'HUI » et corrige la ligne
d'essai en « 30 jours gratuits, sans engagement » ; rien d'autre ne change. Premier usage : `2026-12-24-combien-ce-mois-signature.mp4`.

## Série « une douleur, une preuve » (25 au 28/12/2026)
`outils/serie_25_28/` : trois étapes, sur base jetable et garage fictif.
1. `python3 voitures_dessinees.py <voitures>` : quatre vues dessinées d'une voiture inventée (aucune photo prise ailleurs).
2. `python3 captures.py <captures> <voitures>` : lance le logiciel sur 127.0.0.1:8881, filme les vrais écrans, arrête le serveur et efface la base.
3. `python3 video.py <captures> <voitures> <sortie> [25|26|27|28] [--images]` : planche d'essai avec `--images`, sinon la vidéo finale.
Pour un nouveau sujet : ajouter une entrée dans `V` (accroche, scènes, légendes). Zone sûre : rien d'utile sous y = 1500 ni à droite de x = 965.
Musique : même synthèse originale que `lot_engine.py` (120 bpm, aucun échantillon), basse différente pour chaque vidéo.

## Série « regarder jusqu'au bout » (29/12/2026 au 03/01/2027) et stories du 25 au 28/12
`outils/serie_29_03/` : une forme différente par vidéo (scène d'atelier, jeu chronométré, compte interrompu, personnages, phrase seule, écran partagé), fin commune.
1. `python3 captures.py <captures>` : vrais écrans du logiciel puis de la page « argent-qui-dort », sur 127.0.0.1:8887, base jetable, serveurs arrêtés à la fin .
2. `python3 rendu.py <captures> <sortie> [29 30 31 1 2 3 125 126 127 128] [--images t1,t2,…]` : planche d'essai avec `--images`, sinon la vidéo (environ 1 min chacune).
`moteur.js` = dessin commun ; `v29.js` … `v03.js` = une vidéo par fichier ; `stories.js` = les stories ; `son.py` = musiques et bruitages originaux, synthétisés.
