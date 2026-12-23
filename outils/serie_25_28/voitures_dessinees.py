"""Quatre vues DESSINÉES d'une voiture inventée (aucune marque, aucune photo prise ailleurs), pour remplir « Photos d'arrivée »
du garage fictif. Le profil gauche porte une rayure. Usage : python3 voitures_dessinees.py <dossier>"""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

FOND = '''<defs>
<linearGradient id="mur" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8d949b"/><stop offset="1" stop-color="#c3c7ca"/></linearGradient>
<linearGradient id="sol" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6b6f73"/><stop offset="1" stop-color="#3d4043"/></linearGradient>
<linearGradient id="tole" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5b93cf"/><stop offset=".45" stop-color="#2b66a6"/><stop offset=".55" stop-color="#235a96"/><stop offset="1" stop-color="#153c69"/></linearGradient>
<linearGradient id="vitre" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#9fb6c6"/><stop offset=".5" stop-color="#3a4a57"/><stop offset="1" stop-color="#1d2730"/></linearGradient>
<radialGradient id="jante"><stop offset="0" stop-color="#eceff1"/><stop offset="1" stop-color="#8f979d"/></radialGradient>
<filter id="flou"><feGaussianBlur stdDeviation="14"/></filter></defs>
<rect width="1200" height="900" fill="url(#mur)"/><g stroke="#7d848a" stroke-width="4" opacity=".55"><path d="M0 130H1200M0 250H1200M0 370H1200M0 490H1200"/></g>
<rect y="610" width="1200" height="290" fill="url(#sol)"/>'''
def roue(x, y=655, r=92):
    rayons = "".join(f'<rect x="{x-9}" y="{y-r*.6}" width="18" height="{r*.6}" fill="#c9ced2" transform="rotate({a} {x} {y})"/>' for a in range(0, 360, 60))
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="#15171a"/><circle cx="{x}" cy="{y}" r="{r*.66}" fill="#454b50"/>{rayons}'
            f'<circle cx="{x}" cy="{y}" r="{r*.66}" fill="none" stroke="url(#jante)" stroke-width="10"/><circle cx="{x}" cy="{y}" r="16" fill="#e4e7e9"/>')
def profil(rayure):
    s = '<ellipse cx="600" cy="745" rx="520" ry="34" fill="#111" opacity=".6" filter="url(#flou)"/>'
    s += '<path d="M78 640 C70 560 84 500 150 482 L318 452 C400 352 452 318 560 312 L800 312 C900 316 968 368 1030 452 C1090 466 1122 496 1126 560 L1128 640 C1126 668 1110 676 1080 676 L120 676 C94 676 80 664 78 640Z" fill="url(#tole)"/>'
    s += '<path d="M362 456 C424 376 470 346 560 342 L618 342 L618 458Z" fill="url(#vitre)"/><path d="M642 342 L796 342 C872 346 922 386 966 452 L642 458Z" fill="url(#vitre)"/>'
    s += '<path d="M630 342V640M352 470C340 540 344 600 372 640M906 462C912 520 890 560 866 590" fill="none" stroke="#123256" stroke-width="5"/>'
    s += '<path d="M110 540H1110" stroke="#79abdf" stroke-width="5" opacity=".55"/><rect x="540" y="496" width="66" height="15" rx="7" fill="#153c69"/><rect x="806" y="496" width="66" height="15" rx="7" fill="#153c69"/>'
    s += '<path d="M84 520 L150 500 L170 530 L88 556Z" fill="#f1f4f6"/><path d="M1090 484 L1124 520 L1126 560 L1096 548Z" fill="#c2272d"/>'
    s += '<path d="M200 676 A104 104 0 0 1 408 676Z M806 676 A104 104 0 0 1 1014 676Z" fill="#101418"/><path d="M332 452 q-28 -30 -4 -42 l40 4 q8 24 -6 38Z" fill="#2b66a6" stroke="#123256" stroke-width="3"/>'
    s += roue(304) + roue(910)
    if rayure:
        s += '<g fill="none" stroke-linecap="round"><path d="M452 566 C520 552 570 574 628 560 S742 556 792 574" stroke="#f4f1ea" stroke-width="13"/><path d="M452 569 C520 556 570 578 628 564 S742 560 792 578" stroke="#6c7378" stroke-width="4"/><path d="M500 590 C560 578 620 598 700 586" stroke="#ece8df" stroke-width="7"/></g>'
    return s
def face(arriere):
    f = '#c2272d' if arriere else '#f3f6f8'
    s = '<ellipse cx="600" cy="752" rx="380" ry="34" fill="#111" opacity=".6" filter="url(#flou)"/><rect x="262" y="620" width="96" height="136" rx="22" fill="#15171a"/><rect x="842" y="620" width="96" height="136" rx="22" fill="#15171a"/>'
    s += '<path d="M250 700 C240 600 246 520 300 476 C340 380 370 320 420 300 C520 280 680 280 780 300 C830 320 860 380 900 476 C954 520 960 600 950 700Z" fill="url(#tole)"/><path d="M344 462 C370 380 396 338 430 328 C530 312 670 312 770 328 C804 338 830 380 856 462Z" fill="url(#vitre)"/>'
    s += f'<path d="M272 520 L400 536 L392 584 L262 570Z M928 520 L800 536 L808 584 L938 570Z" fill="{f}"/>'
    s += ('<path d="M440 540H760V600H440Z" fill="#1d2730"/>' if not arriere else '<path d="M300 500H900" stroke="#123256" stroke-width="5"/>')
    s += '<rect x="478" y="622" width="244" height="50" rx="6" fill="#f6f7f8" stroke="#1b1e21" stroke-width="3"/><rect x="478" y="622" width="26" height="50" fill="#2450a6"/><text x="613" y="661" font-family="Inter" font-weight="700" font-size="38" text-anchor="middle" fill="#15171a">GB-317-TR</text>'
    return s
VUES = {"avant": face(False), "profil_gauche": profil(True), "profil_droit": f'<g transform="translate(1200 0) scale(-1 1)">{profil(False)}</g>', "arriere": face(True)}
if __name__ == "__main__":
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1200, "height": 900})
        for k, v in VUES.items():
            pg.set_content(f'<body style="margin:0"><svg width="1200" height="900" viewBox="0 0 1200 900">{FOND}{v}</svg>')
            pg.screenshot(path=str(out / f"{k}.jpg"), type="jpeg", quality=92)
        b.close()
