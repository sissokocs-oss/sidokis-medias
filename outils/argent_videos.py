import sys, glob
sys.path.insert(0, "/home/claude/sidokis-medias/outils")
from lot_engine import *

import lot_engine as _le
_orig = _le.render_scene
def _render_scene(im, sc, k, t):
    # Écran de fin d'avant (logo, phrase en italique, ligne ambre, essai, adresse), seule la ligne ambre change :
    # « OUVERTURE LE 11 JANVIER » devient « ESSAYEZ DÈS AUJOURD'HUI » (décision de Cheick du 14/12 à 0 h 03, #70).
    if sc["kind"] != "end":
        return _orig(im, sc, k, t)
    lg = LOGO.resize((LOGO.width * 2, LOGO.height * 2), Image.LANCZOS).convert("RGBA")
    m = Image.new("L", lg.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, lg.width, lg.height], 60, fill=255)
    lg.putalpha(m); s = 0.7 + 0.3 * back(k / 0.4)
    place(im, lg.resize((int(lg.width * s), int(lg.height * s))), W / 2, 620, glow=1.0)
    d = ImageDraw.Draw(im)
    text_c(d, 870, sc["tag"], F(FRI, 70), CYAN)
    slam(im, "ESSAYEZ DÈS AUJOURD'HUI", 1014, 66, AMBRE, sc["t0"] + 0.2, t)
    text_c(d, 1130, "30 jours d'essai gratuit, sans engagement", F(MED, 44), PAPIER)
    text_c(d, 1230, "sidokis.fr", F(BOLD, 76), PAPIER)
_le.render_scene = _render_scene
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

V["a2-trois-fois"] = [
  dict(kind="hook", dur=2.6, lines=[("564 €", 250, AMBRE, False), ("EN 3 FOIS", 120, PAPIER, False), ("SANS FRAIS.", 120, PAPIER, True)],
       sub="Et Sidokis suit les échéances.", suby=1250, y=500),
  dict(kind="card", dur=4.6, title=[("CHOISISSEZ", PAPIER), ("3 FOIS.", AMBRE)], img=A + "echeancier.png",
       box=(0, 0, 1092, 560), width=960, hl=(0, 140, 1092, 275), cap="Toujours sans frais ni intérêts.", tilt=0.4),
  dict(kind="card", dur=4.2, title=[("LES DATES", PAPIER), ("SONT PRÊTES.", AMBRE)], img=A + "echeancier.png",
       box=(0, 620, 1092, 1900), width=760, cy=1020, hl=(40, 940, 1050, 1075), cap="188 € tous les 30 jours.",
       sub="Tout se modifie avant de valider.", capy=1680, tilt=-0.3),
  dict(kind="card", dur=4.0, title=[("VOUS VALIDEZ.", AMBRE)], img=A + "echeancier.png",
       box=(0, 2970, 1092, 3570), width=960, hl=(0, 2985, 1092, 3115), cap="Encaissée = règlement inscrit.",
       sub="Une échéance impayée n'annule pas la facture.", tilt=0.3),
  dict(kind="end", dur=2.8, tag="Demandez-le à Sidokis"),
]
V["a3-fini-pas-facture"] = [
  dict(kind="hook", dur=2.6, lines=[("FINI.", 190, PAPIER, False), ("PAS ENCORE", 120, AMBRE, False), ("FACTURÉ.", 170, AMBRE, True)],
       sub="Combien dort à l'atelier ?", suby=1250, y=480),
  dict(kind="card", dur=4.6, title=[("SIDOKIS", PAPIER), ("LES LISTE.", AMBRE)], img=A + "afacturer-table.png",
       box=(0, 100, 1086, 570), width=960, hl=(0, 318, 1086, 400), cap="Les OR terminés, sans facture.",
       sub="Avec le montant des lignes.", tilt=0.4),
  dict(kind="card", dur=4.2, title=[("UN CLIC.", CYAN)], img=A + "afacturer-table.png",
       box=(0, 100, 1086, 570), width=960, hl=(600, 410, 1086, 520), hl_at=0.4, cap="La facture se crée avec les lignes de l'OR.",
       sub="Puis l'encaissement s'ouvre.", tilt=0.0, from_x=0),
  dict(kind="card", dur=4.0, title=[("RIEN SANS", PAPIER), ("ACCORD.", AMBRE)], img=A + "apres-facturer.png",
       box=(0, 470, 1170, 960), width=960, hl=(0, 690, 1170, 935), cap="Pas de devis accepté ? Sidokis le dit.",
       sub="Rien n'est facturé sans votre case.", tilt=-0.3),
  dict(kind="end", dur=2.8, tag="Demandez-le à Sidokis"),
]

V["lancement"] = [
  dict(kind="hook", dur=2.6, lines=[("SIDOKIS", 170, PAPIER, False), ("OUVRE", 200, AMBRE, False), ("EN AVANCE.", 150, AMBRE, True)],
       sub="Logiciel de gestion de garage.", suby=1300, y=470),
  dict(kind="card", dur=3.6, title=[("VOS CHIFFRES,", PAPIER), ("EN UNE QUESTION.", AMBRE)], img=A + "q0-answer.png",
       box=BUB0, width=960, hl=(85, 1200, 1030, 1375), cap="L'assistant répond avec vos factures.", tilt=0.4),
  dict(kind="card", dur=3.6, title=[("L'ATELIER", PAPIER), ("DANS LA POCHE.", AMBRE)], img=A + "mecano-liste.png",
       box=(0, 0, 780, 760), width=900, cy=1020, hl=(30, 480, 750, 696), cap="Le mécanicien voit ses véhicules.", tilt=-0.4),
  dict(kind="card", dur=3.6, title=[("LE CLIENT", PAPIER), ("SUIT EN DIRECT.", AMBRE)], img=A + "client-suivi.png",
       box=(0, 0, 780, 760), width=900, cy=1020, hl=(30, 465, 750, 716), cap="Étape par étape, sur son téléphone.", tilt=0.3),
  dict(kind="hook", dur=2.8, lines=[("30 JOURS", 190, AMBRE, False), ("OFFERTS.", 170, PAPIER, True)],
       sub="Sans engagement.", suby=1050, y=600),
  dict(kind="end", dur=2.8, tag="Créez votre garage maintenant"),
]

if __name__ == "__main__":
    render(sys.argv[1], V[sys.argv[1]])
