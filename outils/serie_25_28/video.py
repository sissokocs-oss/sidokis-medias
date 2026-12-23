"""Vidéos verticales « une douleur, une preuve, la fin » (charte ambre), 25 au 28/12/2026. Usage :
  python3 video.py <captures> <voitures> <sortie> [25|26|27|28] [--images t1,t2,…]   (--images : planche d'essai sans encodage)
Différences avec lot_engine.py : zone sûre (rien d'utile sous y = 1500 ni à droite de x = 965, boutons de TikTok, Reels et Shorts), caméra qui
se déplace dans la capture, doigt qui touche, images envoyées directement à ffmpeg. Musique : même synthèse originale que lot_engine.py
(120 bpm, aucun échantillon), basse différente pour chaque vidéo, petit « clic » synthétisé à chaque toucher."""
import json, math, subprocess, sys, wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS, BEAT, CX = 1080, 1920, 30, 0.5, 512
CYAN, AMBRE, PAPIER, GRIS, ROUGE = (63, 216, 240), (245, 165, 36), (242, 244, 245), (196, 190, 181), (255, 92, 80)
ID = "/usr/share/fonts/opentype/inter/"
BLACK, BOLD, MED = ID + "InterDisplay-Black.otf", ID + "InterDisplay-Bold.otf", ID + "Inter-SemiBold.otf"
if not Path(BLACK).exists(): BLACK = ID + "InterDisplay-ExtraBold.otf"
if not Path(BLACK).exists(): BLACK = BOLD
ITAL = "/usr/share/fonts/truetype/google-fonts/ofl/gelasio/Gelasio-Italic[wght].ttf"
C, A = Path(sys.argv[1]), Path(sys.argv[2]); R = json.loads((C / "rects.json").read_text())
_c = {}
def cache(key, make):
    if key not in _c: _c[key] = make()
    return _c[key]
def img(p): return cache(("i", str(p)), lambda: Image.open(p).convert("RGB"))
def cap(n): return img(C / f"{n}.png")
F = lambda f, s: cache(("f", f, s), lambda: ImageFont.truetype(f, s))
def ease(x): x = max(0., min(1., x)); return x * x * (3 - 2 * x)
def back(x): x = max(0., min(1., x)); return 1 + 2.6 * (x - 1) ** 3 + 1.6 * (x - 1) ** 2

yy, xx = np.mgrid[0:H, 0:W]
def lamp(cx, cy, p):
    r = np.sqrt(((xx - cx * W) / W) ** 2 + ((yy - cy * H) / H) ** 2)
    a = np.array([13, 10, 8.]) + (np.clip(1 - r * 1.5, 0, 1) ** 1.6 * p)[..., None] * np.array([150, 80, 14.])
    return Image.fromarray(np.clip(a + np.random.default_rng(3).normal(0, 2.2, (H, W, 1)), 0, 255).astype(np.uint8)).convert("RGBA")
LAMPS = [(.5, .36, 1.15), (.32, .3, 1.15), (.68, .45, 1.1), (.4, .5, 1.2), (.5, .34, 1.25)]

def mot(s, size, fill, font=BLACK):
    def make():
        f = F(font, size); b = f.getbbox(s); im = Image.new("RGBA", (b[2] - b[0] + 20, int(size * 1.35)), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((10 - b[0], 0), s, font=f, fill=fill); return im
    im = cache(("m", s, size, fill, font), make)
    assert im.width <= 950, f"texte trop large : {s} ({im.width})"
    return im
def pose(im, layer, cx, y, z=1., a=1.):
    if z != 1.: layer = layer.resize((max(1, int(layer.width * z)), max(1, int(layer.height * z))), Image.BICUBIC)
    if a < 1.: layer = layer.copy(); layer.putalpha(layer.getchannel("A").point(lambda v: int(v * a)))
    x, y = int(cx - layer.width / 2), int(y - (layer.height - layer.height / z) / 2)
    im.alpha_composite(layer, (max(0, x), max(0, y)), (max(0, -x), max(0, -y)))
def slam(im, s, y, size, fill, k, font=BLACK):
    if k < 0: return
    q = ease(k / .18); pose(im, mot(s, size, fill, font), CX, y, 1.5 - .5 * q if q < 1 else 1., min(1, k / .09))
def halo(w, h, r=36):
    def make():
        g = Image.new("RGBA", (w + 240, h + 240), (0, 0, 0, 0)); ImageDraw.Draw(g).rounded_rectangle([120, 120, 120 + w, 120 + h], r, fill=(255, 181, 71, 150))
        g = g.filter(ImageFilter.GaussianBlur(46)); s = Image.new("RGBA", g.size, (0, 0, 0, 0))
        ImageDraw.Draw(s).rounded_rectangle([120, 142, 120 + w, 142 + h], r, fill=(0, 0, 0, 170)); g.alpha_composite(s.filter(ImageFilter.GaussianBlur(20))); return g
    return cache(("h", w, h, r), make)
def masque(w, h, r=36):
    def make(): m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], r, fill=255); return m
    return cache(("k", w, h, r), make)
def carte(im, src, cam, w, h, cy, dx=0.):
    """Fenêtre w × h posée au centre ; cam = (x, y, largeur) du coin haut gauche vu dans la capture. Rend la conversion source → écran."""
    x, y, cw = cam; ch = cw * h / w
    x, y = max(0, min(x, src.width - cw)), max(0, min(y, src.height - ch))
    assert cw <= src.width + 1 and ch <= src.height + 1, (cam, src.size, ch)
    v = src.resize((w, h), Image.LANCZOS, box=(x, y, min(src.width, x + cw), min(src.height, y + ch))); X, Y = int(CX - w / 2 + dx), int(cy - h / 2)
    g = halo(w, h); im.alpha_composite(g.crop((max(0, 120 - X), 0, g.width, g.height)) if X < 120 else g, (max(0, X - 120), Y - 120)) if X < W else None
    if X < W: im.paste(v, (X, Y), masque(w, h))
    k = w / cw; return lambda px, py: (X + (px - x) * k, Y + (py - y) * k)
def interp(keys, t):
    if t <= keys[0][0]: return keys[0][1]
    for (a, va), (b, vb) in zip(keys, keys[1:]):
        if t < b: q = ease((t - a) / (b - a)); return tuple(i + (j - i) * q for i, j in zip(va, vb))
    return keys[-1][1]

def dessin_hook(im, sc, t):
    kind = sc["dessin"]
    if kind == "rayure":
        q = t / sc["dur"]; carte(im, img(A / "profil_gauche.jpg"), (330 + 40 * q, 380 + 25 * q, 620 - 80 * q), 900, 600, 1010)
    elif kind == "prix":
        for n, (lab, val, col) in enumerate((("ACHETÉE", "62 €", PAPIER), ("VENDUE", "49 €", ROUGE))):
            y = 640 + 330 * n; pls = 1 + (.045 * math.exp(-((t % BEAT) / BEAT) * 5) if n else 0)
            pose(im, mot(lab, 74, GRIS, BOLD), CX, y); pose(im, mot(val, 250, col), CX, y + 62, pls)
    elif kind == "fut":
        f = cache("fut", lambda: fut()); a = 7 * math.sin(t * 2 * math.pi * 1.0)
        g = f.rotate(a, Image.BICUBIC, center=(300, 600)).resize((540, 684), Image.LANCZOS); im.alpha_composite(g, (CX - 270, 700))
    elif kind == "bulle":
        w, h = 880, 330; X, Y = CX - w // 2, 800 + int(6 * math.sin(t * 2 * math.pi)); im.alpha_composite(halo(w, h, 50), (max(0, X - 120), Y - 120), (max(0, 120 - X), 0))
        d = ImageDraw.Draw(im); d.rounded_rectangle([X, Y, X + w, Y + h], 50, fill=(246, 247, 248)); d.polygon([(X + 70, Y + h - 4), (X + 150, Y + h - 4), (X + 60, Y + h + 52)], fill=(246, 247, 248))
        d.text((X + 54, Y + 38), "Votre comptable", font=F(BOLD, 42), fill=(16, 133, 150))
        for n, s in enumerate(("Bonjour, il me manque", "les factures de décembre.")): d.text((X + 54, Y + 112 + 76 * n), s, font=F(MED, 60), fill=(18, 24, 30))
        if t > 1.2: d.rounded_rectangle([X + w - 190, Y - 44, X + w - 20, Y + 44], 44, fill=ROUGE); d.text((X + w - 105, Y), "Rappel", font=F(BOLD, 40), fill="white", anchor="mm")

def fut():
    g = Image.new("RGBA", (600, 760), (0, 0, 0, 0)); d = ImageDraw.Draw(g); x0, x1 = 130, 470
    a = np.zeros((520, x1 - x0, 4), np.uint8); k = np.sin(np.linspace(.35, math.pi - .1, x1 - x0)) ** .8
    for i, v in enumerate((30, 120, 170)): a[..., i] = (v * k + 12)
    a[..., 3] = 255; g.paste(Image.fromarray(a), (x0, 100)); d.ellipse([x0, 580, x1, 670], fill=(16, 62, 90, 255))
    g.paste(Image.fromarray(a[:50]), (x0, 575), Image.fromarray(np.uint8([[255 if ((j - 170) / 170) ** 2 + (i / 45) ** 2 < 1 else 0 for j in range(x1 - x0)] for i in range(50)])))
    for y in (240, 420): d.arc([x0 - 6, y, x1 + 6, y + 90], 0, 180, fill=(120, 205, 240, 255), width=14)
    d.ellipse([x0, 55, x1, 145], fill=(70, 150, 200, 255), outline=(150, 220, 245, 255), width=6); d.ellipse([355, 82, 405, 104], fill=(15, 30, 40, 255))
    d.text((300, 385), "?", font=F(BLACK, 210), fill=AMBRE + (255,), anchor="mm"); return g

def logo():
    s = Image.open(Path(__file__).parents[2] / "images/diaporama-2026-12-23-devis-accepte/6-fin.jpg").convert("RGB").crop((95, 455, 985, 785))
    m = Image.new("L", s.size, 0); ImageDraw.Draw(m).rounded_rectangle([3, 3, s.width - 3, s.height - 3], 105, fill=255); s = s.convert("RGBA"); s.putalpha(m); return s.resize((760, 282), Image.LANCZOS)

def scene(im, sc, t):
    if sc["kind"] == "hook":
        for n, (s, size, col) in enumerate(sc["lignes"]): pose(im, mot(s, size, col), CX, sc.get("y", 300) + sum(l[1] * 1.16 for l in sc["lignes"][:n]), 1 + (.02 * math.exp(-((t % BEAT) / BEAT) * 6)))
        dessin_hook(im, sc, t); pose(im, mot(sc["sous"], 58, CYAN, BOLD), CX, 1385); return
    if sc["kind"] == "fin":
        L = cache("logo", logo); g = halo(760, 282, 90); q = back(t / .35); z = .75 + .25 * q + .012 * t
        im.alpha_composite(g, (CX - g.width // 2, 520 + 141 - g.height // 2)); pose(im, L, CX, 520, z)
        for n, s in enumerate(("Plus simple au quotidien.", "Plus d'argent en fin de mois.")): slam(im, s, 870 + 84 * n, 68, CYAN, t - .15 - .2 * n, ITAL)
        slam(im, "30 jours gratuits,", 1080, 84, AMBRE, t - .55); slam(im, "sans engagement", 1172, 84, AMBRE, t - .65)
        if t > .85: pose(im, mot("sidokis.fr", 96, PAPIER, BOLD), CX, 1310, 1 + .03 * math.exp(-((t % BEAT) / BEAT) * 5), min(1, (t - .85) / .15))
        return
    for n, (s, col) in enumerate(sc["titre"]): slam(im, s, 290 + 122 * n, sc.get("taille", 108), col, t - .02 - .12 * n)
    name = [n for a, n in sc["etats"] if a <= t][-1]; w, h = sc["taille_carte"]; cy = sc.get("cy", 565 + h / 2 + max(0, (760 - h) / 3))
    P = carte(im, cap(name), interp(sc["cam"], t), w, h, cy, (1 - back(t / .4)) * 700); d = ImageDraw.Draw(im)
    for a, b, (x0, y0, x1, y1), col in sc.get("cadres", ()):
        if a <= t < b:
            q = ease((t - a) / .3); p, r = P(x0, y0), P(x1, y1); lim = (CX - w / 2 + 6, cy - h / 2 + 6, CX + w / 2 - 6, cy + h / 2 - 6)
            d.rounded_rectangle([max(lim[0], p[0] - 10), max(lim[1], p[1] - 8), max(lim[0], p[0] - 10) + 40 + (min(lim[2], r[0] + 10) - max(lim[0], p[0] - 10) - 40) * q, min(lim[3], r[1] + 8)], 24, outline=col, width=9)
    for a, (x, y) in sc.get("touches", ()):
        k = t - a
        if -.35 < k < .3:
            p = P(x, y); e = ease((k + .35) / .3); o = Image.new("RGBA", (260, 260), (0, 0, 0, 0)); od = ImageDraw.Draw(o); r = 44 if k < 0 else 36
            if k >= 0: rr = 40 + 80 * k / .3; od.ellipse([130 - rr, 130 - rr, 130 + rr, 130 + rr], outline=CYAN + (int(255 * (1 - k / .3)),), width=10)
            od.ellipse([130 - r, 130 - r, 130 + r, 130 + r], fill=(63, 216, 240, 150), outline=(255, 255, 255, 235), width=6)
            pose(im, o, p[0] + 60 * (1 - e), p[1] - 130 + 110 * (1 - e), 1., e)
    y = cy + h / 2 + 46
    for n, (a, s, size, col) in enumerate(sc.get("legendes", ())):
        if t > a: pose(im, mot(s, size, col, BOLD), CX, y + 80 * n + 24 * (1 - ease((t - a) / .25)), 1., ease((t - a) / .25))

def image(sc_list, t):
    acc = 0.
    for n, sc in enumerate(sc_list):
        if t < acc + sc["dur"] - 1e-6 or n == len(sc_list) - 1: break
        acc += sc["dur"]
    im = cache(("l", n % 5), lambda: lamp(*LAMPS[n % 5])).copy(); k = t - acc; scene(im, sc, k)
    d = ImageDraw.Draw(im); d.rounded_rectangle([CX - 172, 196, CX + 172, 252], 28, fill=(28, 24, 20, 255), outline=(120, 110, 98, 255), width=2)
    d.text((CX, 224), "Garage fictif", font=F(BOLD, 36), fill=PAPIER, anchor="mm")
    if n and k < .09: im.alpha_composite(Image.new("RGBA", (W, H), (255, 226, 175, int(150 * (1 - k / .09)))))
    return im.convert("RGB")

def musique(path, sc_list, graine):
    SR = 44100; dur = sum(s["dur"] for s in sc_list); n = int(dur * SR); a = np.zeros(n); rs = np.random.default_rng(graine)
    def add(t0, s):
        i = int(t0 * SR)
        if 0 <= i < n: s = s[:n - i]; a[i:i + len(s)] += s
    X = lambda d: np.arange(int(d * SR)) / SR
    for b in range(int(dur / BEAT)):
        x = X(.35); add(b * BEAT, .9 * np.sin(2 * np.pi * (48 + 120 * np.exp(-x * 30)) * x) * np.exp(-x * 9))
        x = X(.04); add((b + .5) * BEAT, .16 * rs.standard_normal(len(x)) * np.exp(-x * 90))
        if b % 2: x = X(.16); add(b * BEAT, .3 * rs.standard_normal(len(x)) * np.exp(-x * 24))
    notes = {25: [55, 55, 65.4, 49], 26: [49, 58.3, 65.4, 43.7], 27: [58.3, 58.3, 49, 65.4], 28: [65.4, 49, 55, 73.4]}[graine]
    for i in range(int(dur / (2 * BEAT)) + 1):
        x = X(2 * BEAT); f = notes[i % 4]; add(i * 2 * BEAT, .16 * np.sign(np.sin(2 * np.pi * f * x)) * np.exp(-x * 2.2))
        for j, m in enumerate((4, 6, 5, 8)): x = X(.3); add((i * 2 + j * .5) * BEAT, .07 * np.sin(2 * np.pi * f * m * x) * np.exp(-x * 11))
    acc = 0
    for s in sc_list:
        if acc: x = X(.34); add(acc - .3, .2 * rs.standard_normal(len(x)) * np.sin(np.linspace(0, np.pi, len(x))))
        for tt, _ in s.get("touches", ()): x = X(.05); add(acc + tt, .5 * np.sin(2 * np.pi * 1900 * x) * np.exp(-x * 90))
        acc += s["dur"]
    a[-int(.5 * SR):] *= np.linspace(1, 0, int(.5 * SR)); a = np.tanh(a * 1.3); a = a / np.abs(a).max() * .85
    with wave.open(str(path), "w") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a * 32767).astype(np.int16).tobytes())

mid = lambda k: ((R[k][0] + R[k][2]) / 2, (R[k][1] + R[k][3]) / 2)
FIN = dict(kind="fin", dur=2.5); T = 9.
PH = [mid(f"ph0:{v}") for v in ("avant", "profil_gauche", "profil_droit", "arriere")]
V = {
 25: ("2026-12-25-rayure-photos-arrivee", [
  dict(kind="hook", dur=2.5, lignes=[("« CETTE RAYURE,", 106, PAPIER), ("C'EST VOUS ! »", 124, AMBRE)], dessin="rayure", sous="Vous répondez quoi au client ?"),
  dict(kind="e", dur=4., titre=[("4 PHOTOS", PAPIER), ("À L'ARRIVÉE.", AMBRE)], taille_carte=(800, 780), etats=[(0, "ph0"), (.8, "ph1"), (1.5, "ph2"), (2.2, "ph3"), (2.9, "ph4")],
       cam=[(0, (22, 440, 1030)), (4., (50, 455, 975))], touches=[(.8, PH[0]), (1.5, PH[1]), (2.2, PH[2]), (2.9, PH[3])],
       legendes=[(.5, "Prises avec le téléphone.", 58, PAPIER)]),
  dict(kind="e", dur=3.5, titre=[("LA RAYURE", PAPIER), ("ÉTAIT DÉJÀ LÀ.", AMBRE)], taille_carte=(860, 770), etats=[(0, "ph-carte")], cam=None,
       legendes=[(1.3, "Date, heure et nom notés.", 60, PAPIER)]), FIN]),
 26: ("2026-12-26-piece-vendue-a-perte", [
  dict(kind="hook", dur=2.5, lignes=[("PIÈCE VENDUE", 118, PAPIER), ("À PERTE ?", 130, AMBRE)], dessin="prix", sous="Qui l'a vu, au garage ?"),
  dict(kind="e", dur=4., titre=[("SIDOKIS", PAPIER), ("VOUS PRÉVIENT.", AMBRE)], taille_carte=(900, 520), etats=[(0, "px0"), (.7, "px1"), (.9, "px2"), (1.5, "px3"), (1.7, "px4")],
       cam=[(0, (62, 0, 1046)), (4., (72, 8, 1026))], cadres=[(1.95, T, (108, 418, 1062, 585), ROUGE)],
       legendes=[(.3, "Vous tapez le prix de vente.", 58, PAPIER), (2.2, "« Vous vendriez à perte. »", 60, ROUGE)]),
  dict(kind="e", dur=3.5, titre=[("DÉJÀ FACTURÉ ?", PAPIER), ("C'EST LISTÉ.", AMBRE)], taille=100, taille_carte=(900, 344), etats=[(0, "perte")],
       cam=[(0, (88, 1268, 915)), (3.5, (100, 1273, 890))], cadres=[(1., T, (117, 1448, 975, 1612), ROUGE)],
       legendes=[(.5, "Achetés 124 €, vendus 98 €.", 58, PAPIER), (1.5, "Vous corrigez votre prix.", 58, CYAN)]), FIN]),
 27: ("2026-12-27-combien-reste-dans-le-fut", [
  dict(kind="hook", dur=2.5, lignes=[("FÛT D'HUILE :", 118, PAPIER), ("IL RESTE", 118, PAPIER), ("COMBIEN ?", 150, AMBRE)], dessin="fut", y=275, sous="Sans le secouer, bien sûr."),
  dict(kind="e", dur=3.5, titre=[("TAPEZ LES", PAPIER), ("LITRES VERSÉS.", AMBRE)], taille_carte=(860, 440), etats=[(0, "huile0"), (.8, "huile1"), (1., "huile2"), (1.2, "huile3")],
       cam=None, touches=[(2.1, mid("huile0:bouton"))], legendes=[(.4, "Sur l'ordre de réparation.", 58, PAPIER), (2.3, "Une seule saisie.", 58, CYAN)]),
  dict(kind="e", dur=3., titre=[("LE STOCK", PAPIER), ("SE MET À JOUR.", AMBRE)], taille=104, taille_carte=(900, 610), etats=[(0, "fut-avant"), (.9, "fut-apres")],
       cam=[(0, (290, 28, 775)), (3., (296, 32, 760))], cadres=[(.95, T, (318, 326, 530, 432), CYAN)], legendes=[(.2, "180 L avant la vidange.", 58, PAPIER), (1.1, "175,7 L après.", 64, CYAN)]),
  dict(kind="e", dur=2.5, titre=[("LA FACTURE", PAPIER), ("AUSSI.", AMBRE)], taille_carte=(900, 226), etats=[(0, "facture-huile")], cam=[(0, (38, 402, 890)), (2.5, (46, 406, 874))],
       cadres=[(.6, T, None, AMBRE)], legendes=[(.4, "Huile ajoutée au prix du litre.", 58, PAPIER)]), FIN]),
 28: ("2026-12-28-factures-pour-le-comptable", [
  dict(kind="hook", dur=2.5, lignes=[("LE COMPTABLE", 118, PAPIER), ("ATTEND.", 160, AMBRE)], dessin="bulle", sous="Combien de temps à chercher ?"),
  dict(kind="e", dur=2.5, titre=[("CHOISISSEZ", PAPIER), ("LE MOIS.", AMBRE)], taille_carte=(880, 616), etats=[(0, "jr-periode"), (.7, "jr-periode2")], cam=[(0, (0, 0, 1025)), (2.5, (14, 10, 996))],
       touches=[(1.6, None)], legendes=[(.3, "Dans le journal des ventes.", 58, PAPIER)]),
  dict(kind="e", dur=2.5, titre=[("TOUTES LES", PAPIER), ("FACTURES.", AMBRE)], taille_carte=(880, 740), etats=[(0, "jr-lignes")], cam=[(0, (20, 0, 1046)), (.3, (20, 30, 1046)), (2.4, (20, 3050, 1046))],
       legendes=[(.3, "Date, numéro, client, TVA.", 58, PAPIER)]),
  dict(kind="e", dur=2.5, titre=[("UN CLIC.", CYAN), ("UN TABLEUR.", AMBRE)], taille_carte=(900, 10), etats=[(0, "jr-bouton")], cam=None, touches=[(.9, mid("jr-bouton:bouton"))],
       legendes=[(1.1, "Prêt à envoyer", 60, PAPIER), (1.2, "au comptable.", 60, PAPIER)]), FIN]),
}
# repères lus dans les captures
r = R["ph-carte:nom"]; pw = cap("ph-carte").width; V[25][1][2]["cam"] = [(0, (0, r[3] - pw * 770 / 860 + 22, pw)), (3.5, (pw * .015, r[3] - pw * .97 * 770 / 860 + 20, pw * .97))]
V[25][1][2]["cadres"] = [(1.4, T, (6, r[1] - 4, pw - 12, r[3]), AMBRE)]
l = R["facture-huile:ligne"]; V[27][1][3]["cadres"] = [(.6, T, tuple(l), AMBRE)]
V[28][1][1]["touches"] = [(1.6, mid("jr-periode2:bouton"))]
def cadrer(sc, n, box, w=900):
    """Cadre exactement cette zone de la capture, avec un lent rapprochement."""
    x0, y0, x1, y1 = box; i = cap(n); x0, y0, x1, y1 = max(0, x0), max(0, y0), min(i.width, x1), min(i.height, y1); l, h = x1 - x0, y1 - y0
    sc["taille_carte"] = (w, int(w * h / l)); sc["cam"] = [(0, (x0, y0, l)), (sc["dur"], (x0 + l * .012, y0 + h * .012, l * .976))]
b = R["jr-bouton:bouton"]; cadrer(V[28][1][3], "jr-bouton", (b[0] - 40, 0, b[2] + 40, 9999))
cadrer(V[27][1][1], "huile0", (0, R["huile0:litres"][1] - 92, 9999, R["huile0:bouton"][3] + 22), 880)

if __name__ == "__main__":
    out = Path(sys.argv[3]); out.mkdir(parents=True, exist_ok=True); quels = [int(a) for a in sys.argv[4:] if a.isdigit()] or list(V)
    for q in quels:
        nom, S = V[q]; dur = sum(s["dur"] for s in S)
        if "--images" in sys.argv:
            ts = [float(x) for x in sys.argv[-1].split(",")] if sys.argv[-1] != "--images" else [0, 1.4] + [sum(s["dur"] for s in S[:i]) + f * S[i]["dur"] for i in range(1, len(S)) for f in (.3, .9)]
            P = Image.new("RGB", (len(ts) * 364, 640))
            for i, t in enumerate(ts): P.paste(image(S, t).resize((360, 640), Image.LANCZOS), (i * 364, 0))
            P.save(out / f"planche-{q}.png"); print(q, dur); continue
        wav = out / f"{nom}.wav"; musique(wav, S, q); tmp = out / f"{nom}.tmp.mp4"
        enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", str(wav),
                                "-af", "loudnorm=I=-15:TP=-1.5:LRA=11,alimiter=limit=0.75:level=false", "-ar", "44100", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
                                "-t", f"{dur:.3f}", "-movflags", "+faststart", str(tmp)], stdin=subprocess.PIPE)
        for i in range(round(dur * FPS)): enc.stdin.write(image(S, i / FPS).tobytes())
        enc.stdin.close()
        if enc.wait(): sys.exit("échec de l'encodage")
        tmp.rename(out / f"{nom}.mp4"); wav.unlink(); print("ok", nom, dur)
