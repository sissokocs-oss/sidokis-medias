#!/usr/bin/env python3
"""Contrôle obligatoire avant toute programmation (règle de Cheick, 12/12/2026).

La première image (0,0 s) d'une vidéo doit montrer l'accroche ENTIÈRE : sinon Facebook, Instagram et YouTube
affichent une vignette sombre et la première seconde est perdue. Usage : python3 verif_premiere_image.py video.mp4 [...]
Échec (code 1) si la première image contient nettement moins de détail que l'image la plus détaillée des première seconde.
Ce contrôle automatique NE remplace PAS le regard : extraire aussi l'image (ffmpeg -i v.mp4 -frames:v 1 f0.jpg) et la regarder.
"""
import subprocess, sys
import numpy as np

W, H = 108, 192

def detail(path):
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", path, "-t", "1", "-vf",
                          f"fps=10,scale={W}:{H},format=gray", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(float)
    return [np.abs(np.diff(f, axis=1)).mean() + np.abs(np.diff(f, axis=0)).mean() for f in fr]

bad = 0
for p in sys.argv[1:]:
    e = detail(p)
    ratio = e[0] / max(e)
    ok = ratio >= 0.75
    bad += not ok
    print(("OK   " if ok else "ÉCHEC"), f"{ratio:.0%} du détail maximal à 0,0 s", p)
sys.exit(1 if bad else 0)
