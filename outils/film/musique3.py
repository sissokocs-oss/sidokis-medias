"""Musique originale du film de lancement, v3 : jazz de café romantique et chic (« lounge »), 72 bpm, ré majeur.
Tous les sons sont SYNTHÉTISÉS ici (aucun échantillon, aucune banque General MIDI) : piano électrique en synthèse FM,
vibraphone FM, contrebasse en corde pincée (Karplus-Strong), nappe de cordes, balais, craquement de disque, réverbération
de salle. Composition originale (aucune mélodie existante reprise). Repères du film : rideau 0-6,67 s, groupe à 6,67 s,
pont à 26,7 s, final à 40 s."""
import sys, wave
import numpy as np
from scipy.signal import butter, lfilter, fftconvolve, sosfilt

SR = 44100
BPM = 72; B = 60 / BPM; BAR = 4 * B
TOTAL = 49.0
N = int(TOTAL * SR)
rng = np.random.default_rng(1214)
L = np.zeros(N); R = np.zeros(N)
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def add(sig, t, pan=0., gain=1.):
    i = int(t * SR); j = min(N, i + len(sig))
    if j <= i: return
    s = sig[:j - i] * gain
    L[i:j] += s * np.sqrt((1 - pan) / 2); R[i:j] += s * np.sqrt((1 + pan) / 2)
def add_st(sl, sr, t, gain=1.):
    i = int(t * SR); j = min(N, i + len(sl))
    L[i:j] += sl[:j - i] * gain; R[i:j] += sr[:j - i] * gain

def env_adsr(n, a, d, s, r_start, r):
    t = np.arange(n) / SR
    e = np.where(t < a, t / a, s + (1 - s) * np.exp(-(t - a) / d))
    rel = np.clip(1 - (t - r_start) / r, 0, 1); return e * np.where(t > r_start, rel, 1)

def rhodes(m, dur, vel):
    """Piano électrique FM : barre (1:1) + « tine » brillante (14:1) à l'attaque, trémolo stéréo."""
    f = hz(m); n = int((dur + 1.2) * SR); t = np.arange(n) / SR
    I = (0.9 + 1.8 * vel) * np.exp(-t * 2.5) + 0.25
    tine = 0.35 * vel * np.exp(-t * 18) * np.sin(2 * np.pi * f * 14 * t)
    car = np.sin(2 * np.pi * f * t + I * np.sin(2 * np.pi * f * t) + tine)
    amp = np.exp(-t * (0.9 + f / 900)) * np.clip(1 - (t - dur) / 0.25, 0, 1) * np.minimum(1, t / .002)
    sig = car * amp * vel
    trem = 0.5 + 0.28 * np.sin(2 * np.pi * 4.2 * t)
    return sig * trem, sig * (1 - trem)

def vibes(m, dur, vel):
    f = hz(m); n = int((dur + 2.5) * SR); t = np.arange(n) / SR
    I = 1.4 * np.exp(-t * 9)
    car = np.sin(2 * np.pi * f * t + I * np.sin(2 * np.pi * f * 4 * t))
    amp = np.exp(-t * 0.75) * np.clip(1 - (t - dur - 1.2) / 1.0, 0, 1) * np.minimum(1, t / .003)
    trem = 1 - 0.22 * (0.5 + 0.5 * np.sin(2 * np.pi * 5.3 * t))
    return car * amp * trem * vel

def bass(m, dur, vel):
    """Contrebasse pincée : Karplus-Strong + fondamentale douce."""
    f = hz(m); n = int((dur + .4) * SR); p = int(SR / f)
    buf = lfilter([0.5, 0.5], [1], rng.uniform(-1, 1, p)); out = np.zeros(n)
    for k in range(n):
        out[k] = buf[k % p]
        buf[k % p] = 0.996 * 0.5 * (buf[k % p] + buf[(k + 1) % p])
    t = np.arange(n) / SR
    fund = np.sin(2 * np.pi * f * t) * np.exp(-t * 1.6)
    sig = (0.7 * out + 0.6 * fund) * np.clip(1 - (t - dur) / .12, 0, 1)
    sos = butter(2, 900, "low", fs=SR, output="sos")
    return sosfilt(sos, sig) * vel

PAD_SOS = butter(2, 1700, "low", fs=SR, output="sos")
def pad(m, dur, vel):
    f = hz(m); n = int((dur + 1.8) * SR); t = np.arange(n) / SR
    sig = np.zeros(n)
    for cents in (-9, -4, 0, 4, 9):
        fr = f * 2 ** (cents / 1200); ph = rng.uniform(0, 1)
        sig += 2 * ((fr * t + ph) % 1) - 1
    sig = sosfilt(PAD_SOS, sig / 5)
    amp = np.minimum(1, t / 1.1) * np.clip(1 - (t - dur) / 1.6, 0, 1)
    return sig * amp * vel

def noise_burst(n, lo, hi, dec):
    sos = butter(2, [lo, hi], "band", fs=SR, output="sos")
    t = np.arange(n) / SR; return sosfilt(sos, rng.standard_normal(n)) * np.exp(-t * dec)
def kick(vel):
    n = int(.35 * SR); t = np.arange(n) / SR
    f = 52 + 60 * np.exp(-t * 35); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9) * vel
def brush_tap(vel): return noise_burst(int(.18 * SR), 1800, 7000, 22) * vel
def brush_swish(vel, length):
    n = int(length * SR); t = np.arange(n) / SR
    e = np.minimum(1, t / (length * .6)) * np.exp(-np.maximum(0, t - length * .6) * 18)
    sos = butter(2, [3000, 9000], "band", fs=SR, output="sos")
    return sosfilt(sos, rng.standard_normal(n)) * e * vel
def ride(vel):
    n = int(1.2 * SR); t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * fr * t) for fr in (3150, 4620, 5310, 6870, 7990)) / 5
    return (s * .5 + noise_burst(n, 5000, 12000, 6) * .5) * np.exp(-t * 3.2) * vel

C = {
    "Dmaj9": (38, [54, 57, 61, 64]), "Bm9": (35, [57, 61, 62, 66]), "Gmaj9": (43, [54, 57, 59, 62]),
    "A13sus": (45, [55, 59, 62, 66]), "Gm6": (43, [52, 55, 58, 62]), "F#m7": (42, [52, 57, 61, 64]),
    "B7b9": (47, [51, 57, 60, 63]), "Em9": (40, [55, 59, 62, 66]), "A13": (45, [55, 59, 61, 66]),
}
BARS = ["Dmaj9", "A13sus", "Dmaj9", "Bm9", "Dmaj9", "Bm9", "Gmaj9", "Gm6", "F#m7", "B7b9", "Em9", "A13", "Dmaj9", "Dmaj9"]
MEL = {4: [(0, 1.5, 76), (1.5, .5, 78), (2, 1, 81), (3, 1, 78)],
       5: [(0, 2, 74), (2, .5, 73), (2.5, .5, 74), (3, 1, 76)],
       6: [(0, 1.5, 78), (1.5, .5, 76), (2, 2, 71)],
       7: [(0, 1, 70), (1, 1, 74), (2, 2, 76)],
       8: [(0, 1.5, 73), (1.5, .5, 76), (2, 2, 81)],
       9: [(0, 1, 80), (1, 1, 78), (2, 2, 75)],
       10: [(0, 1.5, 78), (1.5, .5, 79), (2, 2, 78)],
       11: [(0, 1, 76), (1, 1, 73), (2, 1, 71), (3, 1, 69)],
       12: [(0, 4, 74)]}
SWING = 0.62    # croches swinguées

for i, name in enumerate(BARS):
    t0 = i * BAR; bs, voic = C[name]
    intro, groove, final = i < 2, 2 <= i <= 11, i >= 12
    # nappe de cordes (plus présente au pont et au final)
    pv = .055 if intro else (.05 if i < 8 else .075)
    for k, n in enumerate(voic): add(pad(n + 12, BAR, pv), t0, pan=-.5 + k / 3)
    # piano électrique
    if intro:
        for k, n in enumerate(voic + [voic[1] + 12, voic[3] + 12]):
            l, r = rhodes(n, 2.5, .55); add_st(l, r, t0 + k * B / 2, .32)
    elif groove:
        for off, d, v in ((0, 1.3, .6), (1 + SWING, .5, .42), (2.5, 1.0, .5), (3 + SWING, .4, .38)):
            for n in voic:
                l, r = rhodes(n, d * B, v); add_st(l, r, t0 + off * B, .16)
    else:
        for n in [26, 38] + voic + [voic[3] + 12]:
            if n > 45: l, r = rhodes(n, 3.2, .6); add_st(l, r, t0, .2)
    # contrebasse
    if groove:
        nxt = C[BARS[i + 1]][0]
        line = [(0, 1.0, bs, .9), (1.5, .5, bs + 7, .6), (2, 1.0, bs + 7 if name not in ("Gm6", "B7b9") else bs + 3, .8),
                (3 + SWING, .4, nxt + (1 if nxt < bs else -1), .65)]
        for off, d, n, v in line: add(bass(n, d * B, v), t0 + off * B, pan=0., gain=.55)
    if final and i == 12: add(bass(38, BAR * 1.8, .9), t0, gain=.55)
    # balais, grosse caisse feutrée, cymbale ride
    if groove:
        add(kick(.7), t0, gain=.5); add(kick(.45), t0 + (2 + SWING) * B, gain=.5)
        for bt in (1, 3): add(brush_tap(.9), t0 + bt * B, pan=.15, gain=.25)
        for bt in range(4):
            add(brush_swish(.6, B * .9), t0 + bt * B, pan=-.2, gain=.12)
            add(ride(.35), t0 + bt * B, pan=.35, gain=.10); add(ride(.22), t0 + (bt + SWING) * B, pan=.35, gain=.08)
    if i == 1:   # balais qui montent : le rideau se lève
        add(brush_swish(1., BAR), t0, gain=.35)
    # mélodie : vibraphone, doublé à l'octave par le piano électrique
    for off, d, n in MEL.get(i, []):
        add(vibes(n, d * B * .95, .8), t0 + off * B, pan=.2, gain=.24)
        l, r = rhodes(n - 12, d * B * .95, .5); add_st(l, r, t0 + off * B, .10)
    # vibraphone qui scintille sur le rideau et au final
    if i in (0, 13):
        for k, n in enumerate([74, 78, 81, 85, 88, 90]): add(vibes(n, 1.2, .6), t0 + k * B / 3, pan=.4 - k * .12, gain=.14)
    if i == 12:
        add(ride(.8), t0, pan=.3, gain=.2)

# craquement de disque, très discret
crack = np.zeros(N); idx = rng.integers(0, N, 900); crack[idx] = rng.uniform(-1, 1, 900)
crack = lfilter([1], [1, -.6], crack) * .05 + rng.standard_normal(N) * .0015
crack = sosfilt(butter(2, [800, 9000], "band", fs=SR, output="sos"), crack)
L += crack; R += crack[::-1]

# réverbération de salle : réponse impulsionnelle synthétique (2,2 s), gauche et droite décorrélées
def ir(seed):
    r = np.random.default_rng(seed); n = int(2.2 * SR); t = np.arange(n) / SR
    x = r.standard_normal(n) * np.exp(-t * 3.0); x[:int(.012 * SR)] = 0
    return sosfilt(butter(1, 5500, "low", fs=SR, output="sos"), x) / np.sqrt(n)
wetL = fftconvolve(L, ir(1))[:N]; wetR = fftconvolve(R, ir(2))[:N]
k = 0.38 * np.sqrt((L ** 2).mean() / ((wetL ** 2).mean() + 1e-12))
print("rapport réverbération appliqué", round(float(k), 3))
L = L + k * wetL; R = R + k * wetR

mix = np.stack([L, R], 1)
mix = sosfilt(butter(1, 10000, "low", fs=SR, output="sos"), mix, axis=0)   # chaleur
mix = sosfilt(butter(1, 35, "high", fs=SR, output="sos"), mix, axis=0)
mix /= np.max(np.abs(mix)) + 1e-9
mix = np.tanh(mix * 1.4) / np.tanh(1.4)                                     # saturation de bande, douce
f = int(2.2 * SR); mix[-f:] *= np.linspace(1, 0, f)[:, None]
mix[:int(.02 * SR)] *= np.linspace(0, 1, int(.02 * SR))[:, None]
mix *= .9
with wave.open(sys.argv[1], "w") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
print("ok", TOTAL, "s")
