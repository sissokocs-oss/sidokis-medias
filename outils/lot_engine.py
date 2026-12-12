"""Moteur commun du lot hebdomadaire : charte « ambre » de l'épisode 2 (lampe d'atelier, mots qui claquent,
cartes inclinées, éclair à chaque coupe, musique originale 120 bpm). Captures réelles du garage fictif seulement."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, os, shutil, math, wave, subprocess, sys

W, H, FPS = 1080, 1920, 30
BPM = 120; BEAT = 60 / BPM
CYAN = (63, 216, 240); AMBRE = (245, 165, 36); PAPIER = (242, 244, 245); GRIS = (175, 168, 158); LAMPE = (255, 181, 71)
ID = "/usr/share/fonts/opentype/inter/"
BLACK = ID + ("InterDisplay-Black.otf" if os.path.exists(ID + "InterDisplay-Black.otf") else "InterDisplay-Bold.otf")
BOLD = ID + "InterDisplay-Bold.otf"; MED = ID + "Inter-Medium.otf"
FRI = "/home/claude/video/fraunces-latin-300-italic.ttf"
LOGO = Image.open("/home/claude/video/ep2/03-answer.png").convert("RGB").crop((44, 25, 489, 191))
F = lambda f, s: ImageFont.truetype(f, s)
_cache = {}
def img(path):
    if path not in _cache: _cache[path] = Image.open(path).convert("RGB")
    return _cache[path]
def ease(x): x = max(0, min(1, x)); return x * x * (3 - 2 * x)
def back(x): x = max(0, min(1, x)); c = 1.9; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

yy, xx = np.mgrid[0:H, 0:W]
def lamp(cx, cy, power=1.0):
    r = np.sqrt(((xx - cx * W) / W) ** 2 + ((yy - cy * H) / H) ** 2)
    return np.array([13, 10, 8], float) + (np.clip(1 - r * 1.55, 0, 1) ** 1.6 * power)[..., None] * np.array([150, 80, 14], float)
BGS = [lamp(0.5, 0.36), lamp(0.32, 0.30, 1.15), lamp(0.68, 0.45, 1.1), lamp(0.5, 0.5, 1.2), lamp(0.5, 0.34, 1.25), lamp(0.4, 0.4, 1.1)]
VIG = np.clip(1 - (np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H / 2) / H) ** 2) - 0.25) * 1.3, 0.35, 1)[..., None]
rng = np.random.default_rng(7)

def slam(im, s, y, size, fill, t0, t, shake=False, font=None):
    k = (t - t0) / 0.2
    if k < 0: return
    sc = 1.55 - 0.55 * ease(k)
    fnt = F(font or BLACK, int(size * sc))
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    jx = int(math.sin(t * 90) * 9 * max(0, 1 - (k - 1) * 3)) if shake and k >= 1 else 0
    bb = d.textbbox((0, 0), s, font=fnt); w, h = bb[2] - bb[0], bb[3] - bb[1]
    d.text(((W - w) // 2 + jx, y - h * (sc - 1) / 2), s, font=fnt, fill=fill + (int(255 * min(1, k * 2)),))
    im.alpha_composite(layer)

def text_c(d, y, s, font, fill):
    bb = d.textbbox((0, 0), s, font=font); d.text(((W - (bb[2] - bb[0])) // 2, y), s, font=font, fill=fill)

def card_of(src, box, width, radius=34):
    s = src.crop(box); s = s.resize((width, int(s.height * width / s.width)), Image.LANCZOS).convert("RGBA")
    m = Image.new("L", s.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, s.width, s.height], radius, fill=255)
    s.putalpha(m); return s

def tilt(card, amount):
    if abs(amount) < 0.01: return card
    sw, sh = card.size; dx = int(abs(amount) * sw * 0.08); dy = int(abs(amount) * sh * 0.06)
    dst = [(dx, dy), (sw, 0), (sw, sh), (dx, sh - dy)] if amount > 0 else [(0, 0), (sw - dx, dy), (sw - dx, sh - dy), (0, sh)]
    A, B = [], []
    for (x, y), (u, v) in zip(dst, [(0, 0), (sw, 0), (sw, sh), (0, sh)]):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]; B += [u, v]
    coef = np.linalg.solve(np.array(A, float), np.array(B, float))
    return card.transform(card.size, Image.PERSPECTIVE, tuple(coef), Image.BICUBIC)

def place(im, card, cx, cy, glow=0.6):
    g = Image.new("RGBA", (card.width + 220, card.height + 220), (0, 0, 0, 0))
    g.paste(Image.new("RGBA", card.size, LAMPE + (int(170 * glow),)), (110, 110), card.split()[3])
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(48)), (int(cx - g.width / 2), int(cy - g.height / 2)))
    sh = Image.new("RGBA", (card.width + 120, card.height + 120), (0, 0, 0, 0))
    sh.paste(Image.new("RGBA", card.size, (0, 0, 0, 190)), (60, 84), card.split()[3])
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(26)), (int(cx - sh.width / 2), int(cy - sh.height / 2)))
    im.alpha_composite(card, (int(cx - card.width / 2), int(cy - card.height / 2)))
    return int(cx - card.width / 2), int(cy - card.height / 2)

def titles(im, lines, t, t0, y0=270, step=125):
    for n, (s, col) in enumerate(lines):
        slam(im, s, y0 + n * step, 108 if len(s) < 14 else 88, col, t0 + 0.15 * n, t, shake=(n == len(lines) - 1))

def captions(d, k, cap, sub, y=1640):
    if cap and k > 1.4:
        a = ease((k - 1.4) / 0.4); text_c(d, y, cap, F(BOLD, 54), tuple(int(v * a) for v in PAPIER))
    if sub and k > 1.8:
        a = ease((k - 1.8) / 0.4); text_c(d, y + 78, sub, F(MED, 42), tuple(int(v * a) for v in GRIS))

def ring(im, x0, y0, sc, box, top, p, color=AMBRE):
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([x0 + box[0] * sc - 10, y0 + (box[1] - top) * sc - 10, x0 + (box[0] + (box[2] - box[0]) * p) * sc + 10,
                         y0 + (box[3] - top) * sc + 10], 28, outline=color + (255,), width=8)

def render_scene(im, sc, k, t):
    d = ImageDraw.Draw(im); kind = sc["kind"]
    if kind == "hook":
        for n, (s, size, col, shake) in enumerate(sc["lines"]):
            slam(im, s, sc.get("y", 560) + sum(l[1] * 1.2 for l in sc["lines"][:n]), size, col, sc["t0"] + 0.05 + 0.3 * n, t, shake=shake)
        if sc.get("sub") and k > 1.3:
            a = ease((k - 1.3) / 0.3); text_c(d, sc.get("suby", 1230), sc["sub"], F(BOLD, 56), tuple(int(c * a) for c in CYAN))
    elif kind == "type":
        titles(im, sc["title"], t, sc["t0"])
        frames = sc["frames"]; i = min(len(frames) - 1, int(k / sc["typing"] * len(frames)))
        if k < sc["typing"] + 0.3:
            place(im, card_of(img(frames[i]), sc["input"], 1000, 26), W / 2, 1000, glow=0.8)
        else:
            q = ease((k - sc["typing"] - 0.3) / 0.6)
            c = tilt(card_of(img(sc["answer"]), sc["bubble"], int(860 + 100 * q), 34), 0.5 * (1 - q))
            place(im, c, W / 2, 1060 + (1 - back((k - sc["typing"] - 0.3) / 0.7)) * 400, glow=0.8)
    elif kind in ("card", "swap"):
        titles(im, sc["title"], t, sc["t0"])
        src = sc["img"] if kind == "card" or k < sc["swap_at"] else sc["img2"]
        q = ease(k / 0.6); width = sc.get("width", 900)
        z = 1 + sc.get("zoom", 0.03) * k
        c = tilt(card_of(img(src), sc["box"], int(width * z), 34), sc.get("tilt", 0.5) * (1 - q))
        cy = sc.get("cy", 1040)
        x0, y0 = place(im, c, W / 2 + (1 - back(k / 0.7)) * sc.get("from_x", 650), cy, glow=0.9)
        s = c.width / (sc["box"][2] - sc["box"][0])
        hl = sc.get("hl")
        if hl and k > sc.get("hl_at", 0.9):
            p = ease((k - sc.get("hl_at", 0.9)) / 0.5); ring(im, x0 - sc["box"][0] * s, y0, s, hl, sc["box"][1], p,
                                                               CYAN if kind == "swap" and k >= sc["swap_at"] else AMBRE)
        captions(ImageDraw.Draw(im), k, sc.get("cap"), sc.get("sub"), sc.get("capy", 1640))
    elif kind == "end":
        lg = LOGO.resize((LOGO.width * 2, LOGO.height * 2), Image.LANCZOS).convert("RGBA")
        m = Image.new("L", lg.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, lg.width, lg.height], 60, fill=255)
        lg.putalpha(m); s = 0.7 + 0.3 * back(k / 0.4)
        place(im, lg.resize((int(lg.width * s), int(lg.height * s))), W / 2, 620, glow=1.0)
        d = ImageDraw.Draw(im)
        text_c(d, 870, sc["tag"], F(FRI, 70), CYAN)
        slam(im, "OUVERTURE LE 11 JANVIER", 1010, 78, AMBRE, sc["t0"] + 0.2, t)
        text_c(d, 1130, "30 jours d'essai gratuit, sans engagement", F(MED, 44), PAPIER)
        text_c(d, 1230, "sidokis.fr", F(BOLD, 76), PAPIER)

def render(name, scenes):
    cuts = []; t = 0.0
    for sc in scenes: sc["t0"] = t; cuts.append(t); t += sc["dur"]
    dur = t; out = f"/home/claude/video/frames_{name}"
    shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
    prev = None
    for i in range(int(dur * FPS)):
        t = i / FPS; n = max(j for j, c in enumerate(cuts) if t >= c); sc = scenes[n]
        arr = BGS[n % len(BGS)].copy() * (1 + 0.16 * math.exp(-((t % BEAT) / BEAT) * 6))
        grain = rng.normal(0, 6, (H // 2, W // 2, 1)).repeat(2, 0).repeat(2, 1)
        im = Image.fromarray(np.clip(arr * VIG + grain, 0, 255).astype(np.uint8)).convert("RGBA")
        # RÈGLE PREMIÈRE IMAGE (Cheick, 12/12/2026) : la première scène est rendue « posée » dès 0,0 s,
        # jamais en cours d'apparition, pour que la vignette et la première seconde montrent l'accroche entière.
        ts = t
        if n == 0:
            if sc["kind"] == "hook":
                settle = 0.05 + 0.3 * (len(sc["lines"]) - 1) + 0.25
                if sc.get("sub"): settle = max(settle, 1.65)
            else:
                settle = sc.get("settle", 0.7)
            ts = max(t, settle)
        render_scene(im, sc, ts - sc["t0"], ts)
        if sc["kind"] == "swap" and 0 <= t - sc["t0"] - sc["swap_at"] < 0.09:
            im.alpha_composite(Image.new("RGBA", (W, H), (175, 240, 255, int(150 * (1 - (t - sc["t0"] - sc["swap_at"]) / 0.09)))))
        for c in cuts[1:]:
            if 0 <= t - c < 0.09:
                im.alpha_composite(Image.new("RGBA", (W, H), (255, 226, 175, int(190 * (1 - (t - c) / 0.09)))))
        ImageDraw.Draw(im).text((64, 150), "Garage fictif · données de démonstration", font=F(MED, 28), fill=GRIS)
        f = im.convert("RGB")
        if prev is not None and any(0 < t - c < 0.2 for c in cuts[1:]): f = Image.blend(f, prev, 0.3)
        f.save(f"{out}/{i:04d}.png"); prev = f
    SR = 44100; n = int(dur * SR); a = np.zeros(n); rs = np.random.default_rng(len(name))
    for b in range(int(dur / BEAT)):
        s0 = int(b * BEAT * SR); L = min(int(0.35 * SR), n - s0); x = np.arange(L) / SR
        a[s0:s0 + L] += 0.9 * np.sin(2 * np.pi * (48 + 120 * np.exp(-x * 30)) * x) * np.exp(-x * 9)
        h0 = int((b + 0.5) * BEAT * SR); hl = int(0.04 * SR)
        if h0 + hl < n: a[h0:h0 + hl] += 0.16 * rs.standard_normal(hl) * np.exp(-np.arange(hl) / SR * 90)
        if b % 2 == 1:
            sl = min(int(0.16 * SR), n - s0); a[s0:s0 + sl] += 0.3 * rs.standard_normal(sl) * np.exp(-np.arange(sl) / SR * 24)
    for i, fq in enumerate([55, 55, 65.4, 49] * 8):
        s0 = int(i * 2 * BEAT * SR)
        if s0 >= n: break
        L = min(int(2 * BEAT * SR), n - s0); x = np.arange(L) / SR
        a[s0:s0 + L] += 0.16 * np.sign(np.sin(2 * np.pi * fq * x)) * np.exp(-x * 2.2)
    for c in cuts[1:]:
        s0 = int((c - 0.3) * SR); L = int(0.34 * SR); a[s0:s0 + L] += 0.22 * rs.standard_normal(L) * np.sin(np.linspace(0, np.pi, L))
    a[-SR:] *= np.linspace(1, 0, SR); a = a / np.max(np.abs(a)) * 0.85
    wav = f"/home/claude/video/{name}.wav"
    with wave.open(wav, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a * 32767).astype(np.int16).tobytes())
    mp4 = f"/home/claude/video/lot/{name}.mp4"; os.makedirs("/home/claude/video/lot", exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{out}/%04d.png", "-i", wav,
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "26", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
                    "-shortest", "-movflags", "+faststart", mp4], check=True)
    shutil.rmtree(out, ignore_errors=True)
    print("ok", mp4, round(dur, 1))
