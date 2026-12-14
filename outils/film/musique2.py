"""Musique originale du film de lancement, version FESTIVE : smooth jazz funky, 108 bpm, ré majeur, 21 mesures + fin.
Mêmes repères que le film (3 mesures à 108 bpm = 2 mesures à 72 bpm) : rideau 0-6,67 s, entrée du groupe à 6,67 s (le rideau
est levé), visite jusqu'à 26,7 s, gros plans jusqu'à 40 s, final. Rendu FluidSynth, banque General MIDI libre TimGM6mb."""
import sys, wave
import numpy as np
import fluidsynth

SR = 44100
BPM = 108
B = 60 / BPM
BAR = 4 * B
SF = "/usr/share/sounds/sf2/TimGM6mb.sf2"
CH = dict(rhodes=0, bass=1, pad=2, sax=3, harp=4, brass=5, organ=6, drums=9)
PROG = dict(rhodes=4, bass=33, pad=49, sax=65, harp=46, brass=61, organ=17)

Dmaj9 = (38, [54, 57, 61, 64]); Bm9 = (35, [57, 61, 62, 66]); Em9 = (40, [55, 59, 62, 66]); A13 = (45, [55, 59, 61, 66])
Gmaj9 = (43, [54, 57, 59, 62]); Fsm7 = (42, [52, 57, 61, 64]); A7sus = (45, [55, 59, 62, 64])
PROGRESSION = ([Dmaj9, Gmaj9, A7sus] +                       # 1-3 : intro (rideau)
               [Dmaj9, Bm9, Em9, A13] * 2 +                  # 4-11 : groupe, visite
               [Gmaj9, Fsm7, Em9, A13] +                     # 12-15 : pont, gros plans
               [Dmaj9, Bm9, Em9, A13] +                      # 16-19 : final
               [Dmaj9, Dmaj9])                               # 20-21 : accord final

# mélodie de saxophone (mesure : [(temps, durée, note)]), syncopée et chantante
PHRASE_A = [[(0, .5, 74), (.5, .5, 76), (1, 1, 78), (2.5, .5, 76), (3, 1, 74)],
            [(0, .75, 71), (.75, .25, 74), (1, 1.5, 76), (3, .5, 74), (3.5, .5, 71)],
            [(0, .5, 69), (.5, .5, 71), (1, .5, 74), (1.5, 1.5, 76), (3.5, .5, 78)],
            [(0, 1.5, 81), (1.5, .5, 78), (2, 2, 76)]]
PHRASE_B = [[(0, .5, 78), (.5, .5, 81), (1, 1, 83), (2.5, 1.5, 81)],
            [(0, .5, 78), (.5, .5, 76), (1, 1.5, 78), (3, 1, 76)],
            [(0, .5, 74), (.5, .5, 76), (1, 1, 78), (2, .5, 76), (2.5, 1.5, 74)],
            [(0, 1, 73), (1, 1, 76), (2, 2, 81)]]
SAX = {}
for k, m in enumerate(PHRASE_A): SAX[7 + k] = m           # mesures 8-11
for k, m in enumerate(PHRASE_B): SAX[11 + k] = m          # 12-15
for k, m in enumerate(PHRASE_A): SAX[15 + k] = m          # 16-19
SAX[19] = [(0, 4, 86)]                                    # 20 : note tenue aiguë

ev = []
def note(t, d, ch, n, v): ev.append((t, 1, ch, n, v)); ev.append((t + d, 0, ch, n, 0))

for i, (bass, voic) in enumerate(PROGRESSION):
    t0 = i * BAR
    intro, groove, end = i < 3, 3 <= i <= 18, i >= 19
    nxt = PROGRESSION[i + 1][0] if i + 1 < len(PROGRESSION) else bass
    # cordes
    for n in voic: note(t0, BAR + .05, CH["pad"], n + 12 if intro else n, 50 + 12 * (i == 2) if intro else 48)
    # intro : harpe qui monte, orgue doux, roulement de caisse claire qui annonce l'ouverture du rideau
    if intro:
        arp = sorted(set(voic + [x + 12 for x in voic] + [x + 24 for x in voic]))
        for k, n in enumerate(arp): note(t0 + k * B / 3, 1.5, CH["harp"], n, 64 + 6 * i)
        for n in voic: note(t0, BAR, CH["organ"], n, 40 + 10 * i)
        if i == 2:
            for k in range(16):
                note(t0 + 2 * B + k * B / 8, .05, 9, 38, 30 + k * 5)
            note(t0 + 3.75 * B, .3, 9, 49, 90)
    if groove or end:
        # rhodes : accords piqués et syncopés
        for off, d, v in ((0, .4, 80), (1.5, .4, 72), (2.5, .3, 70), (3.5, .4, 74)):
            for n in voic: note(t0 + off * B, d * B, CH["rhodes"], n, v)
    if groove:
        # basse funky : octaves et notes de passage
        for off, d, n, v in ((0, .4, bass, 105), (.75, .2, bass + 12, 85), (1.5, .4, bass, 95), (2, .4, bass + 7, 95),
                             (2.75, .2, bass + 12, 80), (3, .4, bass + 10, 88), (3.5, .45, nxt + (1 if nxt < bass else -1), 85)):
            note(t0 + off * B, d * B, CH["bass"], n, v)
        # batterie : grosse caisse, caisse claire + claquements de mains sur 2 et 4, charleston en doubles croches, tambourin
        for off in (0, 1.75, 2, 3.5 if i % 2 else 2.5): note(t0 + off * B, .1, 9, 36, 96)
        for off in (1, 3): note(t0 + off * B, .1, 9, 38, 90); note(t0 + off * B, .1, 9, 39, 78)
        for k in range(16):
            note(t0 + k * B / 4, .05, 9, 42 if k % 4 != 2 else 46, 58 if k % 2 == 0 else 40)
        for off in (.5, 1.5, 2.5, 3.5): note(t0 + off * B, .05, 9, 54, 46)
        if i in (3, 11, 15): note(t0, 2.5, 9, 49, 92)
        # cuivres : ponctuations
        if i % 2 == 1 or i in (3, 15):
            for n in voic[1:]: note(t0 + 3.5 * B, .35 * B, CH["brass"], n + 12, 88)
    for (bo, d, n) in SAX.get(i, []): note(t0 + bo * B, d * B * .95, CH["sax"], n - 12, 100)
    if end:
        if i == 19:
            for k, n in enumerate([62, 66, 69, 73, 74, 78, 81, 85]): note(t0 + k * B / 4, 2.5, CH["harp"], n, 80)
            for n in voic: note(t0, BAR * 2, CH["brass"], n + 12, 92)
            note(t0, 4.0, 9, 49, 110); note(t0, .1, 9, 36, 110)
            for n in [26, 38]: note(t0, BAR * 2, CH["bass"], n, 100)

ev.sort(key=lambda e: (e[0], e[1]))
fs = fluidsynth.Synth(samplerate=float(SR), gain=0.45)
sfid = fs.sfload(SF)
for name, ch in CH.items():
    if name == "drums": fs.program_select(9, sfid, 128, 0); continue
    fs.program_select(ch, sfid, 0, PROG[name])
    fs.cc(ch, 91, 70 if name in ("pad", "sax", "harp", "brass") else 35)
for ch, vol in ((CH["pad"], 62), (CH["bass"], 112), (CH["rhodes"], 96), (CH["sax"], 110), (CH["brass"], 86), (CH["organ"], 70), (9, 100)):
    fs.cc(ch, 7, vol)
fs.cc(CH["rhodes"], 10, 44); fs.cc(CH["brass"], 10, 84); fs.cc(CH["pad"], 10, 64)
try: fs.set_reverb(0.6, 0.4, 0.9, 0.5)
except Exception: pass

total = len(PROGRESSION) * BAR + 2.4
out = []; t = 0.0
for (te, typ, ch, n, v) in ev + [(total, -1, 0, 0, 0)]:
    k = int(round((te - t) * SR))
    if k > 0: out.append(np.array(fs.get_samples(k), dtype=np.float32)); t = te
    if typ == 1: fs.noteon(ch, n, v)
    elif typ == 0: fs.noteoff(ch, n)
a = np.concatenate(out).reshape(-1, 2)
env = np.sqrt(np.convolve((a ** 2).mean(1), np.ones(int(.4 * SR)) / int(.4 * SR), "same")) + 1e-4
g = np.clip((np.median(env) * 1.1 / env) ** 0.5, 0.6, 2.5)
g = np.convolve(g, np.ones(int(.3 * SR)) / int(.3 * SR), "same")
a = a * g[:, None]
a = np.tanh(a / (np.max(np.abs(a)) + 1e-9) * 1.6) / np.tanh(1.6)       # légère saturation douce, plus de présence
a[:int(.03 * SR)] *= np.linspace(0, 1, int(.03 * SR))[:, None]
f = int(2.0 * SR); a[-f:] *= np.linspace(1, 0, f)[:, None]
a *= .9
with wave.open(sys.argv[1], "w") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a * 32767).astype(np.int16).tobytes())
print("ok", round(len(a) / SR, 1), "s")
