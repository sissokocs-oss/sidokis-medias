"""Musiques et bruitages ORIGINAUX, entièrement synthétisés (aucun échantillon, aucune œuvre reprise). Une ambiance par vidéo."""
import wave
import numpy as np
SR = 44100
X = lambda d: np.arange(int(d * SR)) / SR
N = lambda n: 440 * 2 ** ((n - 69) / 12)
def env(x, a, r): return np.minimum(1, x / a) * np.exp(-x * r)
def note(f, d, r=6., h=(1, .4, .15)): x = X(d); return sum(k * np.sin(2 * np.pi * f * (i + 1) * x) for i, k in enumerate(h)) * env(x, .004, r)
def bruit(d, rs, lisse=1): b = rs.standard_normal(int(d * SR)); return np.convolve(b, np.ones(lisse) / lisse ** .5, "same") if lisse > 1 else b
def kick(d=.35): x = X(d); return np.sin(2 * np.pi * (46 * x + 4 * (1 - np.exp(-x * 30)))) * np.exp(-x * 9)
def glisse(f0, f1, d): x = X(d); return np.sin(2 * np.pi * np.cumsum(np.linspace(f0, f1, len(x))) / SR)

def bruitage(nom, p, rs):
    if nom == "klaxon": x = X(.3); return .3 * np.tanh(2 * (np.sin(2 * np.pi * p * x) + np.sin(2 * np.pi * p * 1.26 * x))) * np.minimum(1, np.minimum(x / .01, (.3 - x) / .04))
    if nom == "crisse": d = .45; return .16 * glisse(2100, 1500, d) * np.sin(np.linspace(0, np.pi, int(d * SR))) * (1 + .5 * bruit(d, rs))
    if nom == "boum": return .9 * kick(.6)[: int(.6 * SR)] + np.pad(.2 * bruit(.12, rs, 8) * np.exp(-X(.12) * 30), (0, int(.6 * SR) - int(.12 * SR)))
    if nom == "impact": return 1.1 * kick(.5) + np.pad(.5 * bruit(.2, rs, 5) * np.exp(-X(.2) * 22), (0, int(.5 * SR) - int(.2 * SR)))
    if nom == "rembobine": d = p; x = X(d); return .22 * np.sin(2 * np.pi * np.cumsum(700 + 900 * (x / d) + 250 * np.sin(2 * np.pi * 17 * x)) / SR) * np.sin(np.pi * x / d) + .05 * bruit(d, rs)
    if nom == "clic": x = X(.05); return .5 * np.sin(2 * np.pi * 1900 * x) * np.exp(-x * 90)
    if nom == "tic": x = X(.07); return .6 * np.sin(2 * np.pi * 1250 * x) * np.exp(-x * 70)
    if nom == "pop": x = X(.12); return .4 * np.sin(2 * np.pi * (500 * x + 2200 * x * x)) * np.exp(-x * 26)
    if nom == "refus": return np.concatenate([.32 * np.tanh(3 * note(N(50), .16, 3)), np.zeros(int(.04 * SR)), .32 * np.tanh(3 * note(N(45), .3, 5))])
    if nom == "leve": d = p; return .1 * np.tanh(2 * glisse(90, 170, d)) * np.sin(np.linspace(0, np.pi, int(d * SR)))
    if nom == "ding": a = note(N(88), 1., 5); b = note(N(93), 1., 4); b = np.pad(b, (int(.09 * SR), 0))[: len(a)]; return .3 * (a + b)
    if nom == "gong": return .5 * (note(N(57), 1.4, 3, (1, .7, .5, .3)) + note(N(63), 1.4, 3))
    if nom == "feutre": d = p; return .12 * bruit(d, rs, 3) * (.6 + .4 * np.sin(2 * np.pi * 9 * X(d))) * np.sin(np.linspace(0, np.pi, int(d * SR)))
    if nom == "sonnerie": x = X(p); return .32 * np.sign(np.sin(2 * np.pi * 11 * x)).clip(0, 1) * (np.sin(2 * np.pi * 1320 * x) + np.sin(2 * np.pi * 1660 * x))
    if nom == "chute": return .3 * glisse(900, 120, .55) * np.linspace(1, .1, int(.55 * SR))
    if nom == "ronfle": x = X(1.1); return .5 * bruit(1.1, rs, 60) * .35 * (1 + np.sign(np.sin(2 * np.pi * 27 * x))) * np.sin(np.pi * x / 1.1) ** 2
    if nom == "souffle": d = .55; return .3 * bruit(d, rs, 6) * .7 * np.sin(np.linspace(0, np.pi, int(d * SR))) ** 2
    if nom == "caisse": a = .35 * note(N(95), .9, 5); b = np.pad(.35 * note(N(100), .8, 5), (int(.1 * SR), 0)); return a + b[: len(a)] if len(b) >= len(a) else a + np.pad(b, (0, len(a) - len(b)))
    if nom == "reveil": x = X(p); return .3 * np.sign(np.sin(2 * np.pi * 14 * x)).clip(0, 1) * np.sin(2 * np.pi * 2100 * x) * np.linspace(1, .4, len(x))
    if nom == "victoire": return .28 * sum(np.pad(note(N(n), 1.1 - i * .09, 3), (int(i * .09 * SR), 0))[: int(.8 * SR)] for i, n in enumerate((60, 64, 67, 72))) + np.pad(kick(.4), (0, int(.8 * SR) - int(.4 * SR)))
    if nom == "tampon": return .6 * kick(.2) + .12 * bruit(.2, rs, 10) * np.exp(-X(.2) * 40)
    raise KeyError(nom)

def ecrire(path, duree, sons, compte):
    n = int(duree * SR); a = np.zeros(n); rs = np.random.default_rng(7); nom, ev = sons["ambiance"], sons["ev"]
    def add(t, s, v=1.):
        i = int(t * SR)
        if 0 <= i < n: s = s[: n - i]; a[i:i + len(s)] += v * s
    fin = max([e[0] for e in ev if e[1] in ("boum", "reveil")] + [0]); vides = [e[0] for e in ev if e[1] == "vide"]
    muet = lambda t: any(v <= t < v + 2.4 for v in vides)
    def seq(pas, f, t0=0.):
        i = 0
        while t0 + i * pas < duree: (None if muet(t0 + i * pas) else f(i, t0 + i * pas)); i += 1
    if nom == "pizz":
        m = [60, 64, 67, 64, 57, 60, 64, 60, 65, 69, 72, 69, 67, 71, 74, 71]
        seq(.23, lambda i, t: add(t, note(N(m[i % 16]), .3, 14), .2)); seq(.92, lambda i, t: add(t, note(N(m[i * 4 % 16] - 24), .5, 6), .4)); seq(.46, lambda i, t: add(t + .23, bruit(.03, rs) * np.exp(-X(.03) * 120), .1))
    elif nom == "suspense":
        seq(.5, lambda i, t: add(t, note(N(33 + (i // 4 % 2)), .45, 5, (1, .8, .5)), .32)); seq(.25, lambda i, t: add(t, note(N([69, 72, 70, 72][i % 4]), .2, 20), .08 if t < 5 else .12)); seq(1., lambda i, t: add(t, kick(), .7 if t > 6.8 else .35))
    elif nom == "compte":
        prec = 0
        for i, k in enumerate(compte):
            if k != prec and i / 100 < 2.95: add(i / 100, note(N(60 + min(24, k % 38 * .6)), .16, 22), .45); prec = k
        add(0, note(N(60), .16, 22), .45); seq(.48, lambda i, t: add(t, kick(), .5), 0); seq(.24, lambda i, t: add(t, note(N([48, 55, 60, 55][i % 4]), .2, 12), .16), 7.35)
    elif nom == "berceuse":
        m = [76, 72, 67, 72, 74, 71, 67, 71, 72, 69, 64, 69, 71, 67, 62, 67]; seq(.36, lambda i, t: add(t, note(N(m[i % 16] + (0 if t < fin else 5)), 1., 4, (1, .15, .3)), .2)); seq(1.44, lambda i, t: add(t, note(N([48, 43, 45, 43][i % 4]), 1.4, 1.6), .25)); seq(.36, lambda i, t: add(t, kick(), .35 if i % 2 == 0 else 0), 5.76)
    elif nom == "coeur":
        def bat(i, t):
            if t < 2.3 or t > 4.9: add(t, kick(), .8); add(t + .17, kick(), .45)
        seq(.5, bat); seq(.25, lambda i, t: add(t, note(N([60, 67, 72, 67, 65, 69, 72, 69][i % 8]), .25, 12), .16), 5.0); seq(1., lambda i, t: add(t, note(N([36, 41][i % 2]), .9, 2.4), .35), 5.0)
        for i in range(5): add(2.5 + i * .5, note(1800, .03, 90), .12)
    elif nom == "groove":
        seq(.5, lambda i, t: add(t, kick(), .75)); seq(.5, lambda i, t: add(t + .25, bruit(.04, rs) * np.exp(-X(.04) * 90), .13)); seq(.25, lambda i, t: add(t, np.tanh(2 * note(N([38, 38, 50, 38, 41, 41, 53, 43][i % 8]), .22, 9)), .2)); seq(1., lambda i, t: add(t + .5, sum(note(N(k), .3, 10) for k in ((62, 65, 69) if i % 4 < 2 else (65, 69, 72))), .08))
    for e in ev:
        if e[1] != "vide": add(e[0], bruitage(e[1], e[2] if len(e) > 2 else None, rs))
    a[-int(.4 * SR):] *= np.linspace(1, 0, int(.4 * SR)); a = np.tanh(a * 1.1); a = a / np.abs(a).max() * .8
    with wave.open(str(path), "w") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a * 32767).astype(np.int16).tobytes())
