"""Version courte (~9,5 s) des vidéos crème « b1 » pour garder le spectateur (consigne de Cheick du 17/12 : > 4 s sur TikTok).

Constat : les vidéos b1 étaient MUETTES (-91 dB), ouvraient sur un titre fixe de 3 s puis des écrans fixes de 4 s,
et finissaient sur « Ouverture le 11 janvier » (interdit depuis D-096). Ici :
- même accroche dès 0,0 s (règle de la première image), tenue 1,8 s au lieu de 3 s ;
- mouvement continu (zoom lent sur chaque écran réel du garage fictif, fondus de 0,3 s) ;
- barre de progression ambre en bas ;
- musique originale synthétisée (outils/film/musique3.py, aucun échantillon) ;
- écran de fin corrigé : « 30 jours gratuits, sans engagement » + « sidokis.fr/essai ».
Usage : python3 version_courte.py source.mp4 sortie.mp4 musique.wav t_accroche t_ecran2 t_ecran3 t_fin
"""
import subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
BG = (239, 233, 226); AMBRE = (239, 168, 26)
ID = "/usr/share/fonts/opentype/inter/"
SEQ = [("hook", 1.8), ("x", .3), ("s2", 2.4), ("x", .3), ("s3", 2.4), ("x", .3), ("end", 2.2)]

def still(src, t):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", src, "-frames:v", "1", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return Image.frombytes("RGB", (W, H), raw[:W * H * 3])

def fix_end(im):
    """Remplace « Ouverture le 11 janvier / 30 jours d'essai gratuit… / sidokis.fr » (y 1230-1560)."""
    d = ImageDraw.Draw(im)
    d.rectangle([0, 1225, W, 1565], fill=BG)
    d.text((72, 1236), "30 jours gratuits,", font=ImageFont.truetype(ID + "Inter-Bold.otf", 58), fill=(5, 1, 0))
    d.text((72, 1304), "sans engagement.", font=ImageFont.truetype(ID + "Inter-Bold.otf", 58), fill=(5, 1, 0))
    d.text((72, 1385), "Votre garage d'essai s'ouvre en 2 minutes", font=ImageFont.truetype(ID + "Inter-Medium.otf", 38), fill=(75, 71, 65))
    f = ImageFont.truetype(ID + "Inter-Bold.otf", 58); label = "sidokis.fr/essai"
    tw = d.textlength(label, font=f)
    d.rounded_rectangle([70, 1460, 70 + tw + 110, 1560], radius=50, fill=AMBRE)
    d.text((125, 1475), label, font=f, fill=(5, 1, 0))
    return im

def zoom(im, k):
    if k <= 1.0005: return im
    w, h = int(W / k), int(H / k); x, y = (W - w) // 2, int((H - h) * .42)
    return im.crop((x, y, x + w, y + h)).resize((W, H), Image.LANCZOS)

def main():
    src, dst, music = sys.argv[1:4]; ts = [float(v) for v in sys.argv[4:8]]
    scenes = {"hook": still(src, ts[0]), "s2": still(src, ts[1]), "s3": still(src, ts[2]), "end": fix_end(still(src, ts[3]))}
    total = sum(d for _, d in SEQ); n = int(round(total * FPS))
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                            "-i", "-", "-i", music, "-map", "0:v", "-map", "1:a", "-t", f"{total:.3f}",
                            "-af", f"afade=t=in:d=0.15,afade=t=out:st={total - .6:.2f}:d=0.6",
                            "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
                            "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", dst], stdin=subprocess.PIPE)
    # zoom par scène : début et fin
    Z = {"hook": (1.0, 1.035), "s2": (1.0, 1.07), "s3": (1.0, 1.07), "end": (1.0, 1.03)}
    order = [s for s, _ in SEQ]
    for i in range(n):
        t = i / FPS; acc = 0
        for j, (name, d) in enumerate(SEQ):
            if t < acc + d or j == len(SEQ) - 1: break
            acc += d
        p = min(1, (t - acc) / d)
        def frame(nm, q):
            z0, z1 = Z[nm]; return zoom(scenes[nm], z0 + (z1 - z0) * q)
        if name == "x":
            a, b = order[j - 1], order[j + 1]
            fr = Image.blend(frame(a, 1.0), frame(b, 0.0), p * p * (3 - 2 * p))
        else:
            fr = frame(name, p)
        d = ImageDraw.Draw(fr)
        d.rectangle([0, H - 14, int(W * t / total), H], fill=AMBRE)
        enc.stdin.write(fr.tobytes())
    enc.stdin.close(); enc.wait()
    print("ok", dst, f"{total:.1f} s")

main()
