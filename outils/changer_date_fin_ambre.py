"""Remplace UNIQUEMENT la ligne « OUVERTURE LE 11 JANVIER » de l'écran de fin d'une vidéo ambre (lot_engine.py),
sans rien changer d'autre (images, rythme, musique, accroche). Décision de Cheick du 17/12/2026 :
« refais-la en identique en ne modifiant que la date d'ouverture. Pourquoi modifier quelque chose qui fonctionne ? »

Méthode : la ligne est « claquée » (slam) 0,2 s après la coupe de l'écran de fin. On prend comme fond propre l'image
juste avant le claquement, on corrige sa luminosité image par image (pulsation au tempo), on efface l'ancienne ligne
et on claque la nouvelle avec la même fonction, la même police et le même instant.
Usage : python3 changer_date_fin_ambre.py source.mp4 sortie.mp4 t_coupe_fin "NOUVEAU TEXTE"
"""
import math, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
AMBRE = (245, 165, 36)
BLACK = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
Y0, Y1 = 972, 1120          # bande de la ligne claquée (au plus gros du claquement)
R0, R1 = 952, 970           # bande de référence de luminosité, juste au-dessus
FEATHER = 10

def ease(x): x = max(0, min(1, x)); return x * x * (3 - 2 * x)

def slam(im, s, y, size, fill, t0, t):
    k = (t - t0) / 0.2
    if k < 0: return
    sc = 1.55 - 0.55 * ease(k)
    fnt = ImageFont.truetype(BLACK, int(size * sc))
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    bb = d.textbbox((0, 0), s, font=fnt); w, h = bb[2] - bb[0], bb[3] - bb[1]
    d.text(((W - w) // 2, y - h * (sc - 1) / 2), s, font=fnt, fill=fill + (int(255 * min(1, k * 2)),))
    im.alpha_composite(layer)

def main():
    src, dst, cut, text = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4]
    t_slam = cut + 0.2
    # taille : même largeur que l'ancienne ligne au plus (« OUVERTURE LE 11 JANVIER » en 78 px)
    probe = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    w_old = probe.textlength("OUVERTURE LE 11 JANVIER", font=ImageFont.truetype(BLACK, 78))
    size = 78
    while probe.textlength(text, font=ImageFont.truetype(BLACK, size)) > w_old and size > 40: size -= 1
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                            "-i", "-", "-i", src, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast",
                            "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", dst], stdin=subprocess.PIPE)
    i_clean = int(round(t_slam * FPS))
    mask = np.ones((Y1 - Y0, 1, 1)); mask[:FEATHER, 0, 0] = np.linspace(0, 1, FEATHER); mask[-FEATHER:, 0, 0] = np.linspace(1, 0, FEATHER)
    clean = None; ref = None; i = 0
    while True:
        buf = dec.stdout.read(W * H * 3)
        if len(buf) < W * H * 3: break
        a = np.frombuffer(buf, np.uint8).reshape(H, W, 3).astype(float)
        if i == i_clean:
            clean = a[Y0:Y1].copy(); ref = a[R0:R1].mean()
        if i >= i_clean:
            ratio = a[R0:R1].mean() / ref
            a[Y0:Y1] = a[Y0:Y1] * (1 - mask) + np.clip(clean * ratio, 0, 255) * mask
            im = Image.fromarray(a.astype(np.uint8)).convert("RGBA")
            slam(im, text, 1010, size, AMBRE, t_slam, i / FPS)
            a = np.asarray(im.convert("RGB"), float)
        enc.stdin.write(a.astype(np.uint8).tobytes()); i += 1
    enc.stdin.close(); enc.wait()
    print("ok", dst, i, "images, taille", size)

main()
