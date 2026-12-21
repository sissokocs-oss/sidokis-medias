"""Diaporama TikTok « Travail terminé, argent pas encaissé ? » (charte ambre, captures du garage fictif).
Usage : python3 a_facturer_slides.py <dossier des captures> <dossier de sortie>. Signature de fin : D-112 (4)."""
import re, sys
from pathlib import Path
src = (Path(__file__).parent / "devis_accepte_slides.py").read_text()
C, OUT = sys.argv[1].rstrip("/") + "/", sys.argv[2].rstrip("/") + "/"
src = re.sub(r'(?m)^S = .*$', 'S = ""', src); src = re.sub(r'(?m)^C = .*$', f'C = {C!r}', src); src = re.sub(r'(?m)^OUT = .*$', f'OUT = {OUT!r}', src)
exec(src.split("# 1. Accroche")[0].replace("/6", "/4"))          # mêmes fonctions de rendu que le premier diaporama

LISTE = C + "p1-a-facturer.png"; FACT = C + "p2-apres.png"
Y0 = int(sys.argv[3]) if len(sys.argv) > 3 else 2260

im = bg(0.5, 0.30, 1.2)
titles(im, [("TRAVAIL TERMINÉ.", PAPIER, 98), ("ARGENT PAS", AMBRE, 118), ("ENCAISSÉ ?", AMBRE, 128)], y0=180)
place(im, card(LISTE, (0, Y0, 1170, Y0 + 1430), 800), W / 2, 1130)
captions(im, "Sidokis liste les OR finis sans facture :", "moins d'oublis, moins de temps à chercher.", y=1670)
frame(im, 1); save(im, "1-accroche.jpg")

im = bg(0.68, 0.40, 1.15)
titles(im, [("UN CLIC :", PAPIER, 120), ("« FACTURER ».", AMBRE, 120)], y0=200)
place(im, card(LISTE, (40, Y0 + 730, 1130, Y0 + 1295), 980), W / 2, 960)
captions(im, "La facture reprend les lignes de l'OR :", "pas de ressaisie.", y=1480)
frame(im, 2); save(im, "2-facturer.jpg")

im = bg(0.32, 0.40, 1.15)
titles(im, [("LA FACTURE", PAPIER, 120), ("EST PRÊTE.", AMBRE, 124)], y0=200)
YF = int(sys.argv[4]) if len(sys.argv) > 4 else 2349
place(im, card(FACT, (40, YF, 1130, YF + 772), 940), W / 2, 980)
captions(im, "Vous encaissez dans la foulée,", "et vous voyez ce qui reste à régler.", y=1500)
frame(im, 3); save(im, "3-facture.jpg")

im = bg(0.5, 0.34, 1.25)
logo = Image.open(Path(__file__).parents[2] / "images/diaporama-2026-12-23-devis-accepte/6-fin.jpg").convert("RGB").crop((95, 455, 985, 785))
m = Image.new("L", logo.size, 0); ImageDraw.Draw(m).rounded_rectangle([3, 3, logo.width - 3, logo.height - 3], 105, fill=255)
logo = logo.convert("RGBA"); logo.putalpha(m)
place(im, logo, W / 2, 560, glow=1.0)
d = ImageDraw.Draw(im)
text_c(d, 820, "Plus simple au quotidien.", F(ITAL, 66), CYAN)
text_c(d, 910, "Plus d'argent en fin de mois.", F(ITAL, 66), CYAN)
text_c(d, 1080, "30 JOURS GRATUITS,", F(BLACK, 80), AMBRE)
text_c(d, 1180, "SANS ENGAGEMENT", F(BLACK, 80), AMBRE)
text_c(d, 1330, "sidokis.fr", F(BOLD, 80), PAPIER)
text_c(d, 1840, "Garage fictif · données de démonstration", F(MED, 30), GRIS)
save(im, "4-fin.jpg")
