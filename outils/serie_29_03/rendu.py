"""Rendu de la série du 29/12/2026 au 03/01/2027. Usage :
  python3 rendu.py <captures> <sortie> [29 30 31 1 2 3 125 126 127 128] [--images t1,t2,…]
125 à 128 : stories de 6 s des vidéos du 25 au 28/12 (leurs écrans sont repris des vidéos déjà faites).
--images : planche d'essai (aucun encodage). Sinon : vidéo finale H.264 30 i/s, musique et bruitages synthétisés ici (son.py)."""
import base64, io, json, subprocess, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
ICI = Path(__file__).parent; sys.path.insert(0, str(ICI)); sys.dont_write_bytecode = True
import son                                                                    # noqa: E402

def main():
    cap, out = Path(sys.argv[1]), Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    quels = [int(a) for a in (sys.argv[3:sys.argv.index("--images")] if "--images" in sys.argv else sys.argv[3:]) if a.isdigit()] or [29, 30, 31, 1, 2, 3, 125, 126, 127, 128]; planche = "--images" in sys.argv
    Image.open(ICI.parents[1] / "images/diaporama-2026-12-23-devis-accepte/6-fin.jpg").convert("RGB").crop((95, 455, 985, 785)).save(cap / "logo-brut.png")
    for j, t, (x0, y0, x1, y1) in ((25, 9.2, (84, 567, 940, 1331)), (26, 9.4, (64, 705, 960, 1044)), (27, 8.5, (64, 617, 960, 1223)), (28, 9.7, (64, 737, 960, 983))):
        v = next((ICI.parents[1] / "videos").glob(f"2026-12-{j}-*.mp4")); r = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", str(v), "-frames:v", "1", "-f", "image2pipe", "-c:v", "png", "-"], capture_output=True, check=True)
        Image.open(io.BytesIO(r.stdout)).crop((x0, y0, x1, y1)).save(cap / f"st{j}.png")
    (out / "stories").mkdir(exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(); g = b.new_page(viewport={"width": 1080, "height": 1920}); g.on("pageerror", lambda e: print("ERREUR", e))
        g.set_content("<canvas id=c width=1080 height=1920></canvas>")
        g.add_script_tag(content="\n".join((ICI / f).read_text() for f in ("moteur.js", "v29.js", "v30.js", "v31.js", "v01.js", "v02.js", "v03.js", "stories.js")) + "\nwindow.V=V;")
        g.evaluate("r=>{R=r;c=document.getElementById('c').getContext('2d',{willReadFrequently:true})}", json.loads((cap / "rects.json").read_text()))
        for f in cap.glob("*.png"):
            g.evaluate("async([n,d])=>{const i=new Image();i.src=d;await i.decode();IMG[n]=i}", [f.stem, "data:image/png;base64," + base64.b64encode(f.read_bytes()).decode()])
        g.evaluate("Promise.all(['900 40px \"Inter Display\"','400 40px Anton','400 40px \"Archivo Black\"','700 40px \"Anonymous Pro\"','italic 400 40px Gelasio'].map(f=>document.fonts.load(f)))")
        img = lambda q, t: base64.b64decode(g.evaluate("([q,t])=>{c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;c.clearRect(0,0,W,H);V[q].render(t);return c.canvas.toDataURL('image/jpeg',.94).slice(23)}", [q, t]))
        for q in quels:
            v = g.evaluate("q=>({nom:V[q].nom,duree:V[q].duree,sons:{ambiance:V[q].sons.ambiance,ev:V[q].sons.ev},compte:V[q].sons.compte?Array.from({length:300},(_,i)=>V[q].sons.compte(i/100)):[]})", q)
            if planche:
                ts = [float(x) for x in sys.argv[-1].split(",")] if sys.argv[-1] != "--images" else [i * v["duree"] / 11.05 for i in range(12)]
                cols = min(6, len(ts)); P = Image.new("RGB", (cols * 330, -(-len(ts) // cols) * 584), "white")
                for i, t in enumerate(ts): P.paste(Image.open(io.BytesIO(img(q, t))).resize((324, 576), Image.LANCZOS), (i % cols * 330, i // cols * 584))
                P.save(out / f"planche-{q}.jpg", quality=92); print(q, v["nom"], v["duree"]); continue
            wav = out / f"{v['nom']}.wav"; son.ecrire(wav, v["duree"], v["sons"], v["compte"]); tmp = out / f"{v['nom']}.tmp.mp4"
            enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-c:v", "mjpeg", "-framerate", "30", "-i", "-", "-i", str(wav), "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
                                    "-af", "loudnorm=I=-15:TP=-2:LRA=11,alimiter=limit=0.7:level=false", "-ar", "44100", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-c:a", "aac", "-b:a", "160k", "-t", f"{v['duree']:.3f}", "-movflags", "+faststart", str(tmp)], stdin=subprocess.PIPE)
            for i in range(round(v["duree"] * 30)): enc.stdin.write(img(q, i / 30))
            enc.stdin.close()
            if enc.wait(): sys.exit("échec de l'encodage")
            tmp.rename(out / f"{v['nom']}.mp4"); wav.unlink(); print("ok", v["nom"], v["duree"], flush=True)
        b.close()

main()
