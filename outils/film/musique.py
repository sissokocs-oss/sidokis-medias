"""Musique originale du film de lancement : smooth jazz cérémonial, 72 bpm, ré majeur, 14 mesures (~46,7 s).
Rendu par FluidSynth (banque General MIDI libre TimGM6mb). Aucune musique existante n'est reprise."""
import sys, wave
import numpy as np
import fluidsynth

SR = 44100
BPM = 72
B = 60 / BPM                     # une noire
BAR = 4 * B
SF = "/usr/share/sounds/sf2/TimGM6mb.sf2"

CH = dict(rhodes=0, bass=1, pad=2, sax=3, harp=4, piano=5, violin=6, drums=9)
PROG = dict(rhodes=4, bass=32, pad=49, sax=66, harp=46, piano=0, violin=40)

CHORDS = [  # (basse, voicing)
    (38, [54, 57, 61, 64]),      # 1 Dmaj9
    (35, [57, 61, 62, 66]),      # 2 Bm9
    (43, [54, 57, 59, 62]),      # 3 Gmaj9
    (45, [55, 59, 62, 66]),      # 4 A13sus4
    (38, [54, 57, 61, 64]),      # 5 Dmaj9
    (42, [52, 57, 61, 64]),      # 6 F#m7
    (35, [57, 61, 62, 66]),      # 7 Bm9
    (40, [56, 59, 62, 66]),      # 8 E9
    (43, [54, 57, 59, 62]),      # 9 Gmaj9
    (45, [55, 59, 61, 66]),      # 10 A13
    (42, [52, 57, 61, 64]),      # 11 F#m7 (puis B7b9)
    (40, [55, 59, 62, 66]),      # 12 Em9 (puis A13)
    (38, [54, 57, 61, 64]),      # 13 Dmaj9
    (38, [54, 57, 61, 64]),      # 14 Dmaj9 (fin)
]
HALF = {10: (47, [57, 60, 63, 66]), 11: (45, [55, 59, 61, 66])}   # 2e moitié des mesures 11 et 12 (index 0)

SAX = {4: [(0, 1.5, 69), (1.5, .5, 71), (2, 2, 73)],
       5: [(0, 1, 76), (1, 1, 73), (2, 2, 69)],
       6: [(0, 1.5, 71), (1.5, .5, 69), (2, 1, 66), (3, 1, 69)],
       7: [(0, 3, 68), (3, 1, 71)],
       8: [(0, 1, 74), (1, 1, 73), (2, 2, 71)],
       9: [(0, 1.5, 73), (1.5, .5, 76), (2, 2, 78)]}
VIOLIN = {10: [(0, 2, 88), (2, 2, 87)], 11: [(0, 2, 86), (2, 2, 85)], 12: [(0, 4, 86)], 13: [(0, 3.5, 86)]}

ev = []      # (temps, type, canal, note, vélocité)
def note(t, d, ch, n, v):
    ev.append((t, 1, ch, n, v)); ev.append((t + d, 0, ch, n, 0))

for i, (bass, voic) in enumerate(CHORDS):
    t0 = i * BAR
    b2, v2 = HALF.get(i, (bass, voic))
    groove = 2 <= i <= 12
    # nappe de cordes : toujours, plus présente à l'ouverture et à la fin
    for n in voic: note(t0, BAR * (0.5 if i in HALF else 1) + 0.05, CH["pad"], n, 62 if groove else 64)
    if i in HALF:
        for n in v2: note(t0 + 2 * B, 2 * B + .05, CH["pad"], n, 52)
    # harpe : glissando d'ouverture (mesures 1-2) et de fin
    if i in (0, 1, 13):
        arp = sorted(set(voic + [x + 12 for x in voic] + [x + 24 for x in voic]))
        for k, n in enumerate(arp):
            note(t0 + k * B / 4, 2.5, CH["harp"], n, 70)
    if i == 0:   # piano seul, accord ouvert
        for n in [38, 50] + voic: note(t0 + 0.02, BAR * 2, CH["piano"], n, 58)
    if groove:
        # rhodes : accord sur 1 et relance sur le « et » de 2 ; 2e accord sur 3 pour les mesures à deux accords
        for n in voic: note(t0, 1.4 * B, CH["rhodes"], n, 82)
        for n in (v2 if i in HALF else voic): note(t0 + 2.5 * B, 1.2 * B, CH["rhodes"], n, 72)
        # basse : fondamentale, quinte, approche chromatique
        nxt = CHORDS[i + 1][0] if i + 1 < len(CHORDS) else bass
        note(t0, 1.8 * B, CH["bass"], bass, 105)
        note(t0 + 2 * B, 1.3 * B, CH["bass"], b2 + 7 if i not in HALF else b2, 95)
        note(t0 + 3.5 * B, .45 * B, CH["bass"], nxt + (1 if nxt < b2 else -1), 70)
        # batterie feutrée : grosse caisse douce, rim-shot sur 2 et 4, charleston swing
        note(t0, .2, CH["drums"], 36, 62)
        note(t0 + 2.5 * B, .2, CH["drums"], 36, 45)
        for bt in (1, 3): note(t0 + bt * B, .2, CH["drums"], 37, 58)
        for bt in range(4):
            note(t0 + bt * B, .1, CH["drums"], 42, 40)
            note(t0 + bt * B + B * 2 / 3, .1, CH["drums"], 42, 30)
        if i in (4, 8): note(t0, 2.0, CH["drums"], 49, 48)
    for (bo, d, n) in SAX.get(i, []): note(t0 + bo * B, d * B * .97, CH["sax"], n, 92)
    for (bo, d, n) in VIOLIN.get(i, []): note(t0 + bo * B, d * B * .98, CH["violin"], n - 12, 84)
    if i == 12:  # finale : piano aigu arpégé
        for k, n in enumerate([74, 78, 81, 85, 88]): note(t0 + k * B / 2, 3.0, CH["piano"], n, 60)
    if i == 13:
        for n in [26, 38, 50, 54, 57, 61, 64, 69]: note(t0, BAR, CH["piano"], n, 66)
        note(t0, 3.0, CH["drums"], 51, 40)

ev.sort(key=lambda e: (e[0], e[1]))
fs = fluidsynth.Synth(samplerate=float(SR), gain=0.5)
sfid = fs.sfload(SF)
for name, ch in CH.items():
    if name == "drums": fs.program_select(9, sfid, 128, 0); continue
    fs.program_select(ch, sfid, 0, PROG[name])
    fs.cc(ch, 91, 90 if name in ("pad", "sax", "harp", "violin", "piano") else 50)   # réverbération
    fs.cc(ch, 93, 30)
fs.cc(CH["sax"], 1, 0)
for ch, vol in ((CH["pad"], 70), (CH["bass"], 100), (CH["rhodes"], 92), (CH["sax"], 96), (CH["violin"], 92), (9, 80)):
    fs.cc(ch, 7, vol)
try: fs.set_reverb(0.85, 0.35, 0.9, 0.7)
except Exception: pass

total = 14 * BAR + 2.5
out = []; t = 0.0
for (te, typ, ch, n, v) in ev + [(total, -1, 0, 0, 0)]:
    k = int(round((te - t) * SR))
    if k > 0: out.append(np.array(fs.get_samples(k), dtype=np.float32)); t = te
    if typ == 1: fs.noteon(ch, n, v)
    elif typ == 0: fs.noteoff(ch, n)
a = np.concatenate(out).reshape(-1, 2)
env = np.sqrt(np.convolve((a ** 2).mean(1), np.ones(int(.4 * SR)) / int(.4 * SR), "same")) + 1e-4
g = np.clip((np.median(env) * 1.15 / env) ** 0.6, 0.6, 3.0)
g = np.convolve(g, np.ones(int(.3 * SR)) / int(.3 * SR), "same")
a = a * g[:, None]
a /= np.max(np.abs(a)) + 1e-9
fade = int(2.5 * SR); a[-fade:] *= np.linspace(1, 0, fade)[:, None]
a[:int(.05 * SR)] *= np.linspace(0, 1, int(.05 * SR))[:, None]
a *= 0.89
with wave.open(sys.argv[1], "w") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a * 32767).astype(np.int16).tobytes())
print("ok", round(len(a) / SR, 1), "s")
