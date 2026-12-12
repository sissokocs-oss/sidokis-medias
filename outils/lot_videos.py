import sys
sys.path.insert(0, "/home/claude/video")
from lot_engine import *

L = "/home/claude/video/lot1/"; E2 = "/home/claude/video/ep2/"; E3 = "/home/claude/video/ep3/"
DETTE_TYPE = [L + f"dette/type-{i:02d}.png" for i in range(1, 26)]
EP2_TYPE = [E2 + f"02-type-{i:02d}.png" for i in range(1, 23)]

V = {
 # 9/12 — Qui me doit de l'argent ?
 "j1-qui-me-doit": [
  dict(kind="hook", dur=2.6, lines=[("996 €", 250, AMBRE, True), ("ON VOUS", 104, PAPIER, False), ("LES DOIT.", 104, PAPIER, True)],
       sub="Vous savez qui ?", suby=1250),
  dict(kind="type", dur=4.6, title=[("DEMANDEZ-LE", PAPIER), ("À SIDOKIS.", AMBRE)], frames=DETTE_TYPE, typing=1.6,
       input=(0, 1860, 1170, 2040), answer=L + "dette/answer.png", bubble=(85, 760, 1025, 1760)),
  dict(kind="card", dur=4.2, title=[("LE PLUS ANCIEN", AMBRE), ("D'ABORD.", PAPIER)], img=L + "dette/answer.png",
       box=(85, 760, 1025, 1760), width=960, hl=(85, 935, 1025, 1062), cap="23 jours sans règlement.",
       sub="D'après les règlements enregistrés.", tilt=0.3),
  dict(kind="card", dur=4.0, title=[("LE RAPPEL", PAPIER), ("EST PRÊT.", CYAN)], img=L + "dette/answer.png",
       box=(85, 760, 1025, 1760), width=960, hl=(85, 1477, 1025, 1735), cap="Vous le relisez. Vous l'envoyez.",
       sub="Rien ne part sans vous.", tilt=-0.3),
  dict(kind="end", dur=2.8, tag="Demandez-le à Sidokis"),
 ],
 # 11/12 — devis à relancer (nouvelle accroche, captures de l'épisode 2)
 "j3-devis-sans-reponse": [
  dict(kind="hook", dur=2.6, lines=[("12 JOURS", 190, AMBRE, True), ("SANS RÉPONSE", 96, PAPIER, False), ("À VOTRE DEVIS.", 96, PAPIER, True)],
       sub="Et personne n'a relancé.", suby=1250),
  dict(kind="type", dur=4.6, title=[("DEMANDEZ-LE", PAPIER), ("À SIDOKIS.", AMBRE)], frames=EP2_TYPE, typing=1.6,
       input=(0, 1850, 1170, 2010), answer=E2 + "03-answer.png", bubble=(90, 770, 1030, 1615)),
  dict(kind="card", dur=4.2, title=[("LE PLUS ANCIEN", AMBRE), ("D'ABORD.", PAPIER)], img=E2 + "03-answer.png",
       box=(90, 770, 1030, 1615), width=960, hl=(90, 1000, 1030, 1135), cap="Classé par ancienneté.",
       sub="Calculé avec les données du garage.", tilt=0.3),
  dict(kind="card", dur=4.4, title=[("LE MESSAGE", PAPIER), ("EST PRÊT.", CYAN)], img=E2 + "05-relancer.png",
       box=(20, 1490, 1150, 2790), width=820, cy=1020, cap="Vous le relisez. Vous l'envoyez.", capy=1660,
       sub="Rien ne part sans vous.", tilt=-0.45),
  dict(kind="end", dur=2.8, tag="Demandez-le à Sidokis"),
 ],
 # 12/12 — le mécanicien sur son téléphone
 "j4-mecanicien-telephone": [
  dict(kind="hook", dur=2.6, lines=[("PLUS DE", 120, PAPIER, False), ("PAPIER", 170, AMBRE, False), ("VOLANT.", 170, AMBRE, True)],
       sub="L'atelier avance sur le téléphone.", suby=1280, y=500),
  dict(kind="card", dur=3.8, title=[("SES VÉHICULES,", PAPIER), ("DANS SA POCHE.", AMBRE)], img=L + "mecano-liste.png",
       box=(45, 720, 1125, 1045), width=980, cy=960, cap="Seulement les OR qui lui sont confiés.", tilt=0.4),
  dict(kind="swap", dur=5.0, title=[("UNE TOUCHE.", CYAN), ("C'EST FAIT.", AMBRE)], img=L + "meca-or-avant.png",
       img2=L + "meca-or-apres.png", swap_at=1.7, box=(100, 1300, 1070, 1810), width=960, cy=980,
       hl=(100, 1550, 1070, 1762), hl_at=0.8, cap="Le client suit l'avancement.", sub="Touché par erreur ? On annule.", tilt=0.3),
  dict(kind="end", dur=2.8, tag="L'atelier, sans papier"),
 ],
 # 13/12 — le passeport de santé
 "j5-passeport": [
  dict(kind="hook", dur=2.6, lines=[("SA VOITURE", 140, PAPIER, False), ("A UNE", 140, PAPIER, False), ("MÉMOIRE.", 170, AMBRE, True)],
       sub="Le passeport de santé.", suby=1300, y=500),
  dict(kind="card", dur=3.8, title=[("CHAQUE VÉHICULE,", PAPIER), ("SON PASSEPORT.", AMBRE)], img=L + "passeport.png",
       box=(0, 440, 1170, 1290), width=940, cap="Ce qui est fait. Ce qui est à prévoir.", tilt=0.4),
  dict(kind="card", dur=3.8, title=[("RIEN NE", PAPIER), ("S'OUBLIE.", AMBRE)], img=L + "passeport.png",
       box=(40, 1470, 1130, 2090), width=940, hl=(40, 1790, 1130, 1900), cap="Noté par l'atelier, daté.",
       sub="Retrouvé au prochain passage.", tilt=-0.4),
  dict(kind="card", dur=3.6, title=[("UN CLIC,", CYAN), ("UN DEVIS.", AMBRE)], img=L + "passeport.png",
       box=(0, 440, 1170, 1290), width=940, hl=(47, 928, 451, 1047), hl_at=0.5, cap="Le devis part du passeport.", tilt=0.0, from_x=0),
  dict(kind="end", dur=2.8, tag="Le passeport de santé du véhicule"),
 ],
 # 14/12 — le chiffrage tel qu'il existe aujourd'hui (+ prévu le 11 janvier)
 "j6-chiffrage": [
  dict(kind="hook", dur=2.8, lines=[("COMBIEN DE", 110, PAPIER, False), ("LOGICIELS", 150, AMBRE, False), ("POUR UN DEVIS ?", 96, PAPIER, True)],
       sub=None, y=540),
  dict(kind="card", dur=3.6, title=[("VOS TEMPS,", PAPIER), ("VOS PRIX.", AMBRE)], img=L + "chiffrage.png",
       box=(110, 1515, 1060, 2030), width=920, hl=(110, 1734, 1060, 1798), cap="Importés depuis votre fichier.", tilt=0.4),
  dict(kind="card", dur=3.4, title=[("UN CLIC", CYAN), ("SUR L'OR.", AMBRE)], img=L + "chif-picker.png",
       box=(0, 0, 732, 582), width=900, hl=(30, 450, 702, 570), hl_at=0.7, cap="Temps × votre taux horaire.", tilt=-0.3),
  dict(kind="card", dur=3.8, title=[("LA LIGNE", PAPIER), ("EST LÀ.", AMBRE)], img=L + "chif-lignes-apres.png",
       box=(30, 0, 936, 1090), width=820, cy=1030, hl=(67, 720, 899, 1057), cap="0,75 h × 65 € — sans ressaisie.",
       sub="Source affichée, à relire.", capy=1660, tilt=0.3),
  dict(kind="hook", dur=3.0, lines=[("PRÉVU LE", 110, PAPIER, False), ("11 JANVIER", 160, AMBRE, True)],
       sub="Temps estimés selon le véhicule.", suby=1000, y=560),
  dict(kind="end", dur=2.8, tag="Le chiffrage dans le devis"),
 ],
 # 15/12 — pièce oubliée (nouvelle accroche, captures de la démo du 10/12)
 "j7-piece-posee": [
  dict(kind="hook", dur=2.6, lines=[("POSÉE.", 190, PAPIER, False), ("PAS", 150, AMBRE, False), ("FACTURÉE.", 170, AMBRE, True)],
       sub="Ça arrive plus souvent qu'on le croit.", suby=1300, y=480),
  dict(kind="card", dur=4.4, title=[("SIDOKIS", PAPIER), ("LE VOIT.", AMBRE)], img=E3 + "blk.png",
       box=None, width=760, cap="Avant que le client reparte.", tilt=0.5),
  dict(kind="card", dur=4.0, title=[("UN CLIC.", CYAN)], img=E3 + "blk.png", box=(0, 935, None, 1221), width=1000, cy=900,
       hl=(81, 958, 778, 1054), hl_at=0.4, cap="La ligne se remplit au prix du stock.", capy=1260, tilt=0.0, from_x=0),
  dict(kind="card", dur=4.0, title=[("FACTURÉE.", AMBRE)], img=E3 + "lines_after.png", box=(0, 0, 966, 1470), width=680,
       cy=1060, hl=(40, 1030, 926, 1420), cap="Rien n'est ajouté sans votre clic.", capy=1680, tilt=-0.4),
  dict(kind="end", dur=2.8, tag="Plus aucune pièce oubliée"),
 ],
}

if __name__ == "__main__":
    name = sys.argv[1]; scenes = V[name]
    for sc in scenes:
        if sc.get("kind") == "card" and sc.get("img"):
            w_, h_ = img(sc["img"]).size
            if sc.get("box") is None: sc["box"] = (0, 0, w_, h_)
            elif sc["box"][2] is None: sc["box"] = (sc["box"][0], sc["box"][1], w_, sc["box"][3])
    render(name, scenes)
