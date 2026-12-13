import sys, glob
sys.path.insert(0, "/home/claude/sidokis-medias/outils")
from lot_engine import *
A = "/home/claude/video/argent/"
TYPE = sorted(glob.glob(A + "q0-type-*.png"))
BUB0 = (60, 1030, 1110, 1700)
V = {
 "a1-combien-ce-mois": [
  dict(kind="hook", dur=2.6, lines=[("COMBIEN", 190, PAPIER, False), ("J'AI FACTURÉ", 112, AMBRE, False), ("CE MOIS-CI ?", 118, AMBRE, True)],
       sub="Sans ouvrir un tableur.", suby=1250, y=520),
  dict(kind="type", dur=4.6, title=[("DEMANDEZ-LE", PAPIER), ("À SIDOKIS.", AMBRE)], frames=TYPE, typing=1.6,
       input=(0, 1870, 1170, 2040), answer=A + "q0-answer.png", bubble=BUB0),
  dict(kind="card", dur=4.0, title=[("LE MOIS,", PAPIER), ("EN UNE LIGNE.", AMBRE)], img=A + "q0-answer.png",
       box=BUB0, width=960, hl=(85, 1200, 1030, 1375), cap="Tiré des factures du garage.",
       sub="Factures annulées exclues.", tilt=0.3),
  dict(kind="card", dur=4.2, title=[("ET QUI", PAPIER), ("N'A PAS PAYÉ ?", AMBRE)], img=A + "q1-answer.png",
       box=(60, 750, 1110, 1745), width=900, cy=1060, hl=(85, 1062, 1030, 1178), cap="Impayée depuis 10 jours.",
       sub="La relance est prête. Rien ne part sans vous.", capy=1680, tilt=-0.3),
  dict(kind="end", dur=2.8, tag="Demandez-le à Sidokis"),
 ],
}
if __name__ == "__main__":
    render(sys.argv[1], V[sys.argv[1]])
