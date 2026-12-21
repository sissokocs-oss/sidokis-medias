"""Écran de fin d'une vidéo ambre « ESSAYEZ DÈS AUJOURD'HUI » : remplace UNIQUEMENT la phrase en italique par la signature fixe
(D-112 (4) : « Plus simple au quotidien. Plus d'argent en fin de mois. ») et la ligne d'essai par la promesse exacte
« 30 jours gratuits, sans engagement » (D-096). Accroche, rythme, musique, captures : inchangés.
Usage : python3 fin_signature_ambre.py source.mp4 sortie.mp4 t_coupe_fin"""
import subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
W, H, FPS = 1080, 1920, 30
ITAL = "/usr/share/fonts/truetype/google-fonts/ofl/gelasio/Gelasio-Italic[wght].ttf"
MED = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"
BANDES = [((846, 966), "Plus simple au quotidien.\nPlus d'argent en fin de mois.", ITAL, 50, (63, 216, 240), 850),
          ((1112, 1196), "30 jours gratuits, sans engagement", MED, 46, (242, 244, 245), 1128)]
src, dst, cut = sys.argv[1], sys.argv[2], float(sys.argv[3])
dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-i", src, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt",
                        "yuv420p", "-c:a", "copy", "-movflags", "+faststart", dst], stdin=subprocess.PIPE)
i, first = 0, int(round(cut * FPS))
while True:
    buf = dec.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    if i >= first:
        a = np.frombuffer(buf, np.uint8).reshape(H, W, 3).astype(float)
        for (y0, y1), *_ in BANDES:                      # fond : interpolation verticale entre les lignes juste au-dessus et au-dessous
            top, bot = a[y0 - 6:y0].mean(0), a[y1:y1 + 6].mean(0)
            k = np.linspace(0, 1, y1 - y0)[:, None, None]
            a[y0:y1] = top * (1 - k) + bot * k + np.random.default_rng(i).normal(0, 1.2, (y1 - y0, W, 1))
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
        for _, s, f, size, col, y in BANDES:
            fnt = ImageFont.truetype(f, size)
            for n, ligne in enumerate(s.split("\n")):
                d.text(((W - d.textlength(ligne, font=fnt)) / 2, y + n * 56), ligne, font=fnt, fill=col)
        buf = im.tobytes()
    enc.stdin.write(buf); i += 1
enc.stdin.close(); enc.wait(); print("ok", dst, i, "images")
