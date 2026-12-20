"""Diaporama TikTok « Le client accepte le devis sur son téléphone » (charte ambre, captures du garage fictif)."""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

S = "/tmp/claude-0/-home-claude/eeea5a52-90cf-5548-83a4-4c5cdc29ad32/scratchpad/"
C = S + "cap/"
OUT = S + "diapo/"
W, H = 1080, 1920
CYAN = (63, 216, 240); AMBRE = (245, 165, 36); PAPIER = (242, 244, 245); GRIS = (175, 168, 158); LAMPE = (255, 181, 71)
I = "/usr/share/fonts/opentype/inter/"
BLACK, BOLD, MED = I + "Inter-Black.otf", I + "Inter-Bold.otf", I + "Inter-Medium.otf"
ITAL = "/usr/share/fonts/truetype/google-fonts/ofl/gelasio/Gelasio-Italic[wght].ttf"
F = lambda f, s: ImageFont.truetype(f, s)
yy, xx = np.mgrid[0:H, 0:W]


def bg(cx=0.5, cy=0.36, power=1.1):
    r = np.sqrt(((xx - cx * W) / W) ** 2 + ((yy - cy * H) / H) ** 2)
    a = np.array([13, 10, 8], float) + (np.clip(1 - r * 1.55, 0, 1) ** 1.6 * power)[..., None] * np.array([150, 80, 14], float)
    return Image.fromarray(np.clip(a, 0, 255).astype("uint8")).convert("RGBA")


def text_c(d, y, s, font, fill):
    bb = d.textbbox((0, 0), s, font=font)
    d.text(((W - (bb[2] - bb[0])) // 2, y), s, font=font, fill=fill)
    return bb[3] - bb[1]


def card(path, box, width, radius=30):
    s = Image.open(path).convert("RGB").crop(box)
    s = s.resize((width, int(s.height * width / s.width)), Image.LANCZOS).convert("RGBA")
    m = Image.new("L", s.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, s.width, s.height], radius, fill=255)
    s.putalpha(m)
    return s


def place(im, c, cx, cy, glow=0.9):
    g = Image.new("RGBA", (c.width + 220, c.height + 220), (0, 0, 0, 0))
    g.paste(Image.new("RGBA", c.size, LAMPE + (int(170 * glow),)), (110, 110), c.split()[3])
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(48)), (int(cx - g.width / 2), int(cy - g.height / 2)))
    sh = Image.new("RGBA", (c.width + 120, c.height + 120), (0, 0, 0, 0))
    sh.paste(Image.new("RGBA", c.size, (0, 0, 0, 190)), (60, 84), c.split()[3])
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(26)), (int(cx - sh.width / 2), int(cy - sh.height / 2)))
    x0, y0 = int(cx - c.width / 2), int(cy - c.height / 2)
    im.alpha_composite(c, (x0, y0))
    return x0, y0


def frame(im, n):
    d = ImageDraw.Draw(im)
    text_c(d, 1840, "Garage fictif · données de démonstration", F(MED, 30), GRIS)
    d.text((60, 70), "Sidokis", font=F(BOLD, 40), fill=CYAN)
    d.text((W - 130, 74), f"{n}/6", font=F(BOLD, 36), fill=GRIS)


def titles(im, lines, y0=200):
    d = ImageDraw.Draw(im); y = y0
    for s, col, size in lines:
        y += text_c(d, y, s, F(BLACK, size), col) + 30
    return y


def captions(im, cap, sub, y=1600):
    d = ImageDraw.Draw(im)
    if cap: text_c(d, y, cap, F(BOLD, 52), PAPIER)
    if sub: text_c(d, y + 76, sub, F(MED, 40), GRIS)


def save(im, name):
    im.convert("RGB").save(OUT + name, quality=93)


import os
os.makedirs(OUT, exist_ok=True)

# 1. Accroche, avec le téléphone déjà visible
im = bg(0.5, 0.30, 1.2)
titles(im, [("LE DEVIS ?", PAPIER, 120), ("IL L'ACCEPTE", AMBRE, 104), ("SUR SON TÉLÉPHONE.", AMBRE, 84)], y0=190)
c = card(C + "c1-devis.png", (0, 0, 1170, 1290), 760)
place(im, c, W / 2, 1160)
captions(im, "Sans repasser au garage.", None, y=1660)
frame(im, 1); save(im, "1-accroche.jpg")

# 2. Le garage prépare et envoie
im = bg(0.32, 0.30, 1.15)
titles(im, [("VOUS L'ENVOYEZ.", AMBRE, 110)], y0=200)
c = card(C + "g1p-devis-tel.png", (40, 820, 1250, 1160), 900, 26)
place(im, c, W / 2, 560)
c2 = card(C + "g1p-devis-tel.png", (40, 7170, 1250, 8040), 860)
place(im, c2, W / 2, 1120)
captions(im, "Par WhatsApp, SMS ou e-mail,", "avec le lien du devis. Il part quand vous l'envoyez.", y=1620)
frame(im, 2); save(im, "2-envoi.jpg")

# 3. Le client ouvre le lien
im = bg(0.68, 0.40, 1.1)
titles(im, [("IL L'OUVRE", PAPIER, 120), ("D'UN TOUCHER.", AMBRE, 110)], y0=190)
c = card(C + "c0-activer.png", (0, 0, 1170, 1260), 780)
place(im, c, W / 2, 1040)
captions(im, "Le code est déjà dans le lien :", "il touche « Activer », son devis s'affiche.", y=1560)
frame(im, 3); save(im, "3-ouvre.jpg")

# 4. Il confirme
im = bg(0.5, 0.45, 1.2)
titles(im, [("« OUI,", PAPIER, 120), ("J'ACCEPTE. »", AMBRE, 120)], y0=190)
c = card(C + "c3-confirmer.png", (0, 0, 1170, 1700), 700)
place(im, c, W / 2, 1060)
captions(im, "Une confirmation, puis c'est fait.", None, y=1620)
frame(im, 4); save(im, "4-confirme.jpg")

# 5. Le garage le voit
im = bg(0.5, 0.34, 1.25)
titles(im, [("VOUS LE VOYEZ", PAPIER, 104), ("AUSSITÔT.", AMBRE, 120)], y0=200)
c = card(C + "c4-accepte.png", (0, 0, 1170, 1080), 640)
place(im, c, W / 2, 820)
c2 = card(C + "g3-devis-accepte.png", (575, 740, 1330, 985), 980, 22)
place(im, c2, W / 2, 1330)
captions(im, "L'accord arrive dans Sidokis,", "avec la date et le montant.", y=1600)
frame(im, 5); save(im, "5-garage.jpg")

# 6. Fin
im = bg(0.5, 0.34, 1.25)
logo = Image.open(S + "chk/2026-12-09-qui-me-doit-ouvert-14-decembre-fin.png").convert("RGB").crop((95, 452, 987, 788))
m = Image.new("L", logo.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, logo.width, logo.height], 60, fill=255)
logo = logo.convert("RGBA"); logo.putalpha(m)
place(im, logo, W / 2, 620, glow=1.0)
d = ImageDraw.Draw(im)
text_c(d, 870, "Le devis, accepté du bout du doigt", F(ITAL, 62), CYAN)
text_c(d, 1010, "30 JOURS GRATUITS,", F(BLACK, 80), AMBRE)
text_c(d, 1110, "SANS ENGAGEMENT", F(BLACK, 80), AMBRE)
text_c(d, 1260, "sidokis.fr", F(BOLD, 80), PAPIER)
text_c(d, 1840, "Garage fictif · données de démonstration", F(MED, 30), GRIS)
save(im, "6-fin.jpg")
print("ok")
