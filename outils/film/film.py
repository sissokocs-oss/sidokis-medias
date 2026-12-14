"""Film de lancement « Sidokis ouvre ses portes » (vertical 1080×1920, 30 i/s, ~49 s).
Captures réelles du garage FICTIF (base jetable). Usage : python3 film.py <début> <fin> <dossier_images>"""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
BPM = 72; BAR = 4 * 60 / BPM
CAP = "/tmp/claude-0/-home-claude/5d0c841d-9e71-5c8b-a549-e821c93cc869/scratchpad/cap/"
DESK = CAP + "desk/"; VID = "/home/claude/video/argent/"
META = json.load(open(DESK + "meta.json"))
GF = "/usr/share/fonts/truetype/google-fonts/ofl/"
SERIF_I = GF + "crimsontext/CrimsonText-Italic.ttf"; SERIF_SBI = GF + "crimsontext/CrimsonText-SemiBoldItalic.ttf"
ID = "/usr/share/fonts/opentype/inter/"
BLACK = ID + "InterDisplay-Black.otf"; BOLD = ID + "InterDisplay-Bold.otf"; SEMI = ID + "InterDisplay-SemiBold.otf"
MED = ID + "Inter-Medium.otf"; LIGHT = ID + "InterDisplay-Light.otf"
AMBRE = (245, 165, 36); OR_ = (255, 205, 120); PAPIER = (244, 240, 232); GRIS = (170, 162, 150); CYAN = (110, 220, 240)
_f = {}
def F(p, s):
    k = (p, s)
    if k not in _f: _f[k] = ImageFont.truetype(p, s)
    return _f[k]
def ease(x): x = max(0., min(1., x)); return x * x * (3 - 2 * x)
def ease_out(x): x = max(0., min(1., x)); return 1 - (1 - x) ** 3
def ease_io(x): x = max(0., min(1., x)); return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2

# ---------- fond : lampe d'atelier chaude, vignette, grain léger ----------
yy, xx = np.mgrid[0:H, 0:W]
def lamp(cx, cy, power):
    r = np.sqrt(((xx - cx * W) / W) ** 2 + ((yy - cy * H) / H) ** 2)
    return np.array([10, 8, 7], float) + (np.clip(1 - r * 1.4, 0, 1) ** 1.8 * power)[..., None] * np.array([150, 82, 18], float)
VIG = np.clip(1 - (np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H / 2) / H) ** 2) - .28) * 1.25, .3, 1)[..., None]
BG_A = lamp(.5, .44, 1.0) * VIG; BG_B = lamp(.5, .40, 1.45) * VIG
rng = np.random.default_rng(14)

def text_c(im, y, s, font, fill, alpha=1., spacing=0, shadow=True):
    if alpha <= 0: return
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    if spacing:
        widths = [d.textlength(ch, font=font) for ch in s]; total = sum(widths) + spacing * (len(s) - 1)
        x = (W - total) / 2
        for ch, w in zip(s, widths):
            d.text((x, y), ch, font=font, fill=fill + (int(255 * alpha),)); x += w + spacing
    else:
        w = d.textlength(s, font=font); d.text(((W - w) / 2, y), s, font=font, fill=fill + (int(255 * alpha),))
    if shadow:
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh.putalpha(layer.split()[3].point(lambda v: v * .6))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    im.alpha_composite(layer)

# ---------- particules dorées (poussière dans la lumière) ----------
def sprite(r):
    s = Image.new("L", (r * 4, r * 4), 0); ImageDraw.Draw(s).ellipse([r, r, 3 * r, 3 * r], fill=255)
    s = s.filter(ImageFilter.GaussianBlur(r * .7)); im = Image.new("RGBA", s.size, OR_ + (0,)); im.putalpha(s); return im
SPR = [sprite(r) for r in (3, 5, 8)]
PART = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(-6, 6), rng.uniform(-28, -10), rng.integers(0, 3), rng.uniform(.25, .8),
         rng.uniform(0, 6.28)) for _ in range(70)]
def particles(im, t, k=1.):
    for (x0, y0, vx, vy, s, a, ph) in PART:
        x = (x0 + vx * t + 20 * math.sin(t * .5 + ph)) % W; y = (y0 + vy * t) % H
        sp = SPR[s]; al = a * k * (.6 + .4 * math.sin(t * 1.3 + ph))
        if al <= 0.02: continue
        tmp = sp.copy(); tmp.putalpha(sp.split()[3].point(lambda v, al=al: int(v * al)))
        im.alpha_composite(tmp, (int(x - sp.width / 2), int(y - sp.height / 2)))

# ---------- moniteur ----------
MW, MH = 1020, 638; MX, MY = (W - MW) // 2, 760
SCREENS = {}
ZMAX = 1.9
def screen(name):
    if name not in SCREENS:
        SCREENS[name] = Image.open(DESK + f"d-{name}.png").convert("RGB").resize((int(MW * ZMAX), int(MH * ZMAX)), Image.LANCZOS)
    return SCREENS[name]
def bezel():
    b = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(b)
    d.rounded_rectangle([MX - 22, MY - 22, MX + MW + 22, MY + MH + 22], 26, fill=(14, 15, 18, 255), outline=(70, 66, 60, 255), width=2)
    d.polygon([(W / 2 - 70, MY + MH + 22), (W / 2 + 70, MY + MH + 22), (W / 2 + 110, MY + MH + 120), (W / 2 - 110, MY + MH + 120)], fill=(22, 22, 25, 255))
    d.rounded_rectangle([W / 2 - 200, MY + MH + 116, W / 2 + 200, MY + MH + 132], 8, fill=(30, 30, 34, 255))
    return b
BEZEL = bezel()
GLOW = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(GLOW).rounded_rectangle([MX - 60, MY - 60, MX + MW + 60, MY + MH + 60], 60, fill=(255, 170, 60, 110))
GLOW = GLOW.filter(ImageFilter.GaussianBlur(70))
S = MW / 1440

def cursor_img():
    c = Image.new("RGBA", (60, 80), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    pts = [(4, 4), (4, 58), (18, 45), (28, 70), (38, 66), (28, 41), (46, 41)]
    d.polygon([(x + 3, y + 3) for x, y in pts], fill=(0, 0, 0, 120)); d.polygon(pts, fill=(255, 255, 255, 255), outline=(10, 10, 10, 255))
    return c
CURSOR = cursor_img()

def cam(z, fx, fy):
    """Fenêtre visible (en px CSS 1440×900) pour un zoom z centré sur (fx, fy)."""
    w, h = 1440 / z, 900 / z
    x0 = min(max(fx - w / 2, 0), 1440 - w); y0 = min(max(fy - h / 2, 0), 900 - h)
    return x0, y0, w, h

def monitor(im, name, k, zoom, name2=None, mix=0., focus=(720, 450)):
    im.alpha_composite(GLOW)
    im.alpha_composite(BEZEL)
    x0, y0, w, h = cam(zoom, *focus)
    def view(n):
        src = screen(n); f = src.width / 1440
        return src.crop((int(x0 * f), int(y0 * f), int((x0 + w) * f), int((y0 + h) * f))).resize((MW, MH), Image.BILINEAR)
    v = view(name)
    if name2 and mix > 0: v = Image.blend(v, view(name2), mix)
    m = Image.new("L", (MW, MH), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, MW, MH], 8, fill=255)
    im.paste(v, (MX, MY), m)
    ref = Image.new("RGBA", (MW, MH), (255, 255, 255, 0)); dr = ImageDraw.Draw(ref)
    dr.polygon([(0, 0), (MW * .45, 0), (MW * .25, MH), (0, MH)], fill=(255, 255, 255, 14)); im.alpha_composite(ref, (MX, MY))
    return x0, y0, zoom

def to_screen(px, py, view):
    x0, y0, z = view
    return MX + (px - x0) * S * z, MY + (py - y0) * S * z

def shutter():
    sh = Image.new("RGBA", (W, H + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
    slat = 54
    for y in range(0, H + 40, slat):
        for j in range(slat):
            v = 150 - 70 * (j / slat) + (18 if j < 4 else 0) - (55 if j > slat - 5 else 0)
            d.line([(0, y + j), (W, y + j)], fill=(int(v * .78), int(v * .76), int(v * .74), 255))
    arr = np.array(sh).astype(float); arr[..., :3] += rng.normal(0, 4, arr[..., :3].shape)
    sh = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(sh)
    d.rectangle([0, H + 4, W, H + 40], fill=(40, 38, 36, 255))
    # lettrage peint sur le rideau
    lay = Image.new("RGBA", sh.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
    def ct(y, s, font, fill, sp=0):
        if sp:
            ws = [dl.textlength(c, font=font) for c in s]; x = (W - sum(ws) - sp * (len(s) - 1)) / 2
            for c, w in zip(s, ws): dl.text((x, y), c, font=font, fill=fill); x += w + sp
        else:
            w = dl.textlength(s, font=font); dl.text(((W - w) / 2, y), s, font=font, fill=fill)
    ct(560, "LUNDI 14 DÉCEMBRE 2026", F(BOLD, 42), (18, 16, 14, 250), sp=6)
    ct(660, "SIDOKIS", F(BLACK, 200), (250, 246, 238, 250))
    ct(900, "ouvre ses portes.", F(SERIF_SBI, 128), (232, 150, 28, 250))
    ct(1120, "Le logiciel de gestion de garage", F(BOLD, 46), (18, 16, 14, 250))
    sh.alpha_composite(lay)
    return sh
SHUTTER = shutter()

def lightbar(im, y, k):
    g = Image.new("RGBA", (W, 400), (0, 0, 0, 0)); dg = ImageDraw.Draw(g)
    dg.rectangle([0, 180, W, 220], fill=(255, 190, 90, int(200 * k)))
    g = g.filter(ImageFilter.GaussianBlur(60)); im.alpha_composite(g, (0, int(y - 200)))

def card(src, width, radius=30):
    s = src.resize((width, int(src.height * width / src.width)), Image.LANCZOS).convert("RGBA")
    m = Image.new("L", s.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, s.width, s.height], radius, fill=255); s.putalpha(m)
    return s
def place(im, c, cx, cy, angle=0., glow=.7):
    if angle: c = c.rotate(angle, resample=Image.BICUBIC, expand=True)
    g = Image.new("RGBA", (c.width + 240, c.height + 240), (0, 0, 0, 0))
    g.paste(Image.new("RGBA", c.size, (255, 175, 70, int(150 * glow))), (120, 120), c.split()[3])
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(55)), (int(cx - g.width / 2), int(cy - g.height / 2)))
    sh = Image.new("RGBA", (c.width + 120, c.height + 120), (0, 0, 0, 0))
    sh.paste(Image.new("RGBA", c.size, (0, 0, 0, 200)), (60, 90), c.split()[3])
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(28)), (int(cx - sh.width / 2), int(cy - sh.height / 2)))
    im.alpha_composite(c, (int(cx - c.width / 2), int(cy - c.height / 2)))

def phone(src, width):
    inner = card(src, width - 28, 34)
    ph = Image.new("RGBA", (width, inner.height + 28), (0, 0, 0, 0))
    ImageDraw.Draw(ph).rounded_rectangle([0, 0, width - 1, inner.height + 27], 48, fill=(12, 12, 14, 255), outline=(80, 76, 70, 255), width=2)
    ph.alpha_composite(inner, (14, 14)); return ph

# ---------- éléments préparés ----------
A = META["assistant"]["panel"]
ASSIST = Image.open(DESK + "d-assistant.png").convert("RGB").crop((int(A[0] * 2), int(A[1] * 2), int((A[0] + A[2]) * 2), int((A[1] + A[3]) * 2)))
ASSIST_C = card(ASSIST.crop((0, 0, 780, 500)), 860, 28)
MECA = phone(Image.open(VID + "mecano-liste.png").convert("RGB").crop((0, 0, 780, 1300)), 430)
CLIENT = phone(Image.open(VID + "client-suivi.png").convert("RGB").crop((0, 0, 780, 1300)), 430)
ECH = card(Image.open(VID + "echeancier.png").convert("RGB").crop((0, 0, 1092, 1130)), 760, 26)
LOGO = Image.open(VID + "q0-answer.png").convert("RGB").crop((44, 25, 489, 191))
LOGO_C = card(LOGO, 640, 70)

# ---------- montage ----------
T_SHUT0, T_SHUT1 = 2.0, 5.6
TOUR0 = 2 * BAR
TOUR = [("aujourdhui", "AUJOURD'HUI", "Votre journée, d'un coup d'œil.", (430, 300)),
        ("ordetail", "L'ORDRE DE RÉPARATION", "Sidokis vous dit l'étape suivante.", (760, 330)),
        ("planning", "PLANNING ATELIER", "Qui fait quoi, et quand.", (760, 560)),
        ("passeport", "PASSEPORT DE SANTÉ", "La mémoire de chaque véhicule.", (760, 420)),
        ("relancer", "FACTURES À RELANCER", "Le message est prêt. Rien ne part sans vous.", (760, 470))]
TOUR_D = 6 * BAR / len(TOUR)
CLOSE0 = 8 * BAR
FINAL0 = 12 * BAR
END = 49.0

def link_pos(name):
    x, y, w, h = META["or" if name == "ordetail" else name]["link"]; return (x + min(w * .3, 70), y + h / 2)

def caption(im, t, t0, t1, label, line):
    a = ease((t - t0) / .5) * (1 - ease((t - (t1 - .35)) / .35))
    if a <= 0: return
    dy = (1 - ease_out((t - t0) / .7)) * 30
    text_c(im, 470 + dy, label, F(SEMI, 40), AMBRE, a, spacing=7)
    text_c(im, 540 + dy, line, F(SERIF_I, 76 if len(line) < 34 else 62), PAPIER, a)

ANN0, ANN1 = 4.9, 10.2      # la phrase de Cheick, en majuscules, reste ~5 s à l'écran
def annonce(im, t):
    if not (ANN0 <= t < ANN1): return
    a = ease((t - ANN0) / .6) * (1 - ease((t - (ANN1 - .45)) / .45))
    text_c(im, 250, "FORT DU SUCCÈS", F(BLACK, 76), PAPIER, a)
    text_c(im, 340, "DE SA PHASE DE TEST,", F(BLACK, 76), PAPIER, a)
    text_c(im, 450, "SIDOKIS OUVRE SES PORTES", F(BLACK, 62), AMBRE, a)
    text_c(im, 535, "PLUS TÔT QUE PRÉVU !", F(BLACK, 74), AMBRE, a)

def frame(t):
    bg = BG_A if t < FINAL0 else BG_A * (1 - ease((t - FINAL0) / 2)) + BG_B * ease((t - FINAL0) / 2)
    pulse = 1 + .05 * math.sin(t * 2 * math.pi / (60 / BPM))
    grain = rng.normal(0, 4, (H // 2, W // 2, 1)).repeat(2, 0).repeat(2, 1)
    im = Image.fromarray(np.clip(bg * pulse + grain, 0, 255).astype(np.uint8)).convert("RGBA")
    if t < TOUR0:
        # scène 1 : le rideau de garage se lève sur le logiciel
        monitor(im, "aujourdhui", 0, 1.0)
        particles(im, t, ease((t - T_SHUT0) / 2))
        p = ease_io((t - T_SHUT0) / (T_SHUT1 - T_SHUT0))
        if p < 1:
            y = -p * (H + 60)
            lightbar(im, y + H + 20, min(1, p * 4) * (1 - p * .5))
            im.alpha_composite(SHUTTER, (0, int(y)))
        annonce(im, t)
    elif t < CLOSE0:
        # scène 2 : la visite du logiciel, comme le verra le garagiste
        i = min(len(TOUR) - 1, int((t - TOUR0) / TOUR_D)); ti = t - TOUR0 - i * TOUR_D
        name, label, line, focus = TOUR[i]
        nxt = TOUR[i + 1][0] if i + 1 < len(TOUR) else None
        # caméra : la page arrive en vue d'ensemble, on s'approche de ce qui compte, puis on recule
        zin = ease_io((ti - .35) / 1.1); zout = ease_io((ti - 2.1) / .7)
        zoom = 1.0 + .85 * zin * (1 - zout)
        if not nxt: zoom = 1.0 + .85 * zin
        click_at = TOUR_D - .5
        mix = ease((ti - click_at - .08) / .35) if nxt else 0
        view = monitor(im, name, 0, zoom, nxt, mix, focus)
        particles(im, t, .55)
        if t < ANN1: annonce(im, t)
        else: caption(im, t, max(ANN1, TOUR0 + i * TOUR_D), TOUR0 + (i + 1) * TOUR_D, label, line)
        # souris : elle se pose sur la page, puis va cliquer l'onglet suivant du menu
        if nxt:
            p0 = (focus[0] + 40, focus[1] + 30); p1 = link_pos(nxt)
            q = ease_io((ti - 2.75) / (click_at - 2.75))
            cx = p0[0] + (p1[0] - p0[0]) * q; cy = p0[1] + (p1[1] - p0[1]) * q - math.sin(q * math.pi) * 40
        else:
            cx, cy = focus[0] + 40 + 20 * math.sin(ti), focus[1] + 30
        X, Y = to_screen(cx, cy, view)
        if MX <= X <= MX + MW - 30 and MY <= Y <= MY + MH - 40:
            if nxt and click_at <= ti < click_at + .45:
                r = (ti - click_at) / .45; d = ImageDraw.Draw(im)
                d.ellipse([X - 10 - 40 * r, Y - 10 - 40 * r, X + 10 + 40 * r, Y + 10 + 40 * r], outline=AMBRE + (int(255 * (1 - r)),), width=5)
            im.alpha_composite(CURSOR, (int(X - 4), int(Y - 4)))
        text_c(im, MY + MH + 175, "Garage fictif · données de démonstration", F(MED, 26), GRIS, .8, shadow=False)
    elif t < FINAL0:
        # scène 3 : les fonctions qu'on ne trouve pas ailleurs, en gros plan
        particles(im, t, .7)
        seg = [(CLOSE0, CLOSE0 + 4.4), (CLOSE0 + 4.4, CLOSE0 + 8.9), (CLOSE0 + 8.9, FINAL0)]
        for j, (a0, a1) in enumerate(seg):
            if not (a0 <= t < a1): continue
            k = (t - a0) / (a1 - a0); enter = ease_out((t - a0) / .8); out = 1 - ease((t - (a1 - .35)) / .35)
            if j == 0:
                caption(im, t, a0, a1, "SIDOKIS ASSISTANT IA", "« Qui me doit de l'argent ? »")
                text_c(im, 1700, "Il répond avec les chiffres du garage.", F(SERIF_I, 54), PAPIER, enter * out)
                c = ASSIST_C.copy(); c.putalpha(c.split()[3].point(lambda v: int(v * out)))
                place(im, c, W / 2, 1160 + (1 - enter) * 300, angle=2 * (1 - k))
            elif j == 1:
                caption(im, t, a0, a1, "LE MÉCANICIEN · LE CLIENT", "L'atelier sur le téléphone.")
                text_c(im, 1700, "Le client suit les travaux en direct.", F(SERIF_I, 54), PAPIER, enter * out)
                for ph, cx, ang, dl in ((MECA, W / 2 - 235, 4, 0), (CLIENT, W / 2 + 235, -4, .25)):
                    e = ease_out((t - a0 - dl) / .8); c = ph.copy(); c.putalpha(c.split()[3].point(lambda v: int(v * out)))
                    place(im, c, cx, 1150 + (1 - e) * 500, angle=ang * (1 - .5 * k), glow=.5)
            else:
                caption(im, t, a0, a1, "PAIEMENT EN 3 FOIS", "Toujours sans frais ni intérêts.")
                text_c(im, 1700, "Les dates et les montants sont prêts.", F(SERIF_I, 54), PAPIER, enter * out)
                c = ECH.copy(); c.putalpha(c.split()[3].point(lambda v: int(v * out)))
                place(im, c, W / 2, 1160 + (1 - enter) * 300, angle=-2 * (1 - k))
        text_c(im, 160, "Garage fictif · données de démonstration", F(MED, 26), GRIS, .8, shadow=False)
    else:
        # scène 4 : l'ouverture
        tf = t - FINAL0
        particles(im, t, 1.0)
        s = .85 + .15 * ease_out(tf / 1.2); lg = LOGO_C.resize((int(LOGO_C.width * s), int(LOGO_C.height * s)))
        lg.putalpha(lg.split()[3].point(lambda v: int(v * ease(tf / .8))))
        place(im, lg, W / 2, 560, glow=1.0)
        text_c(im, 780, "Sidokis est ouvert.", F(SERIF_SBI, 104), PAPIER, ease((tf - .6) / .8))
        text_c(im, 960, "VOTRE PREMIER MOIS EST OFFERT", F(BOLD, 56), AMBRE, ease((tf - 1.6) / .6), spacing=2)
        text_c(im, 1050, "Sans engagement.", F(MED, 46), PAPIER, ease((tf - 2.2) / .6))
        text_c(im, 1250, "sidokis.fr", F(BLACK, 120), PAPIER, ease((tf - 3.0) / .7))
        text_c(im, 1410, "Créez votre garage maintenant.", F(SERIF_I, 66), OR_, ease((tf - 3.6) / .7))
        fade = ease((t - (END - 1.2)) / 1.2)
        if fade > 0: im.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * fade))))
    return im.convert("RGB")

if __name__ == "__main__":
    a, b, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    os.makedirs(out, exist_ok=True)
    for i in range(a, b):
        frame(i / FPS).save(f"{out}/{i:05d}.jpg", quality=93)
