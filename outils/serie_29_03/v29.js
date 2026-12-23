/* 29/12 : petite scène animée. Deux voitures, un seul pont, 14 h. Rembobinage, puis le vrai refus du planning. */
(() => {
const SOL = 1560, ROUGE = "#e5402f", BLEU = "#2477c9";
function decor(h, m) {
  c.fillStyle = "#cfe0e6"; c.fillRect(0, 0, W, SOL); for (let i = 0; i < 9; i++) { c.fillStyle = i % 2 ? "#c5d8df" : "#d3e3e9"; c.fillRect(i * 124 - 20, 0, 124, SOL); }
  c.fillStyle = "#7f8d95"; c.fillRect(0, SOL, W, H - SOL); c.fillStyle = "#6f7d85"; c.fillRect(0, SOL, W, 16); for (let i = -1; i < 12; i++) poly([[i * 110 + 30, 1720], [i * 110 + 85, 1720], [i * 110 + 45, 1768], [i * 110 - 10, 1768]], i % 2 ? "#f5c02a" : "#2a3238");
  /* étagère et outils au fond */ rr(40, 690, 230, 250, 10, "#a9bfc8"); for (let i = 0; i < 4; i++) { const x = 70 + i * 48; rr(x, 716, 16, 120 - i * 14, 8, "#5d7580"); cercle(x + 8, 716, 18, "#5d7580"); } rr(830, 700, 200, 236, 10, "#a9bfc8"); for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) rr(848 + i * 58, 716 + j * 72, 48, 56, 6, ["#d98a10", "#4a8aa5", "#e9eef1"][(i + j) % 3]);
  horloge(CX, 800, 118, h, m);
}
function pont(z) { /* z = hauteur levée */ for (const x of [250, 774]) { rr(x - 24, 1050, 48, SOL - 1050, 8, "#f5c02a"); rr(x - 40, SOL - 22, 80, 24, 6, "#d19a10"); } rr(226, 1018, 572, 44, 10, "#e0aa12"); txt("PONT 1", CX, 1041, 34, "#2a3238", { g: 900 }); rr(238, SOL - 30 - z, 548, 20, 8, "#39454d"); }
function titre(l1, l2, k, col = ROUGE) { txt(l1, CX, 300, 124, "#14202a", { k }); txt(l2, CX, 436, 124, col, { k: k - .1 }); }
V[29] = {
  nom: "2026-12-29-deux-voitures-un-pont", duree: 14.4,
  sons: { ambiance: "pizz", ev: [[.55, "klaxon", 392], [1.0, "klaxon", 311], [1.95, "crisse"], [2.45, "boum"], [4.55, "rembobine", 1.0], [6.75, "clic"], [7.0, "refus"], [9.7, "leve", 1.0], [10.9, "ding"], [12.1, "boum"]] },
  render(t) {
    if (t < 4.55 || (t >= 4.55 && t < 5.5)) {
      const rew = t >= 4.55, u = rew ? mix(4.55, 0, ease((t - 4.55) / .9)) : t, a = ease(u / 2.0); decor(14, u < 2 ? mix(-3, 0, u / 2) : 0); pont(0);
      const secousse = u > 1.95 && u < 2.5 ? tremble(u, 60) * 10 * (1 - (u - 1.95) / .55) : 0, xr = mix(170, 272, a) - secousse, xb = mix(870, 752, a) + secousse;
      mecano(CX, SOL - 10, .98, { tete: u < 2 ? Math.sin(u * 5) : Math.sin(u * 9), oh: u > 1.2, bras: u > 2 ? .85 + .1 * Math.sin(u * 14) : .1 });
      voiture(xr, SOL + 40, 1.06, ROUGE, { roue: a * 5, humeur: -1, phare: u % .5 < .3 ? 1 : .3, pen: u > 1.9 && u < 2.3 ? .02 : 0 }); voiture(xb, SOL + 40, 1.06, BLEU, { dir: -1, roue: a * 5, humeur: -1, phare: u % .5 > .2 ? 1 : .3 });
      if (!rew) {
        if (t < 2.45) { titre("14 H. UN PONT.", "DEUX VOITURES.", 9); } else titre("QUI REPART", "FÂCHÉ ?", t - 2.45);
        bulle(270, 1125, 400, 128, ["J'ai rendez-vous !"], 45, { k: t - .5, px: -40 }); bulle(766, 1240 - 10, 330, 112, ["Moi aussi !"], 48, { k: t - 1.15, px: 60 });
      } else { c.fillStyle = "rgba(20,32,42,.28)"; c.fillRect(0, 0, W, H); for (let i = 0; i < 7; i++) { const y = (i * 311 + t * 2600) % H; c.fillStyle = "rgba(255,255,255,.5)"; c.fillRect(0, y, W, 9); c.fillStyle = "rgba(255,255,255,.16)"; c.fillRect(0, y + 14, W, 40); } etiq("ON REMBOBINE", CX, 360, 104, "#14202a", "#f5c02a", { k: t - 4.55 }); for (const d of [0, 120]) poly([[CX + 90 - d, 520], [CX + 90 - d, 660], [CX - 20 - d, 590]], "#fff"); }
    } else if (t < 9.35) { /* la veille : on planifie, le logiciel refuse */
      const k = t - 5.5; decor(17, 40); pont(0); c.fillStyle = "rgba(14,28,38,.5)"; c.fillRect(0, 0, W, H);
      const ph = 60 + 1500 * (1 - rebond(k / .4)), x = 112, w = 800, y = 520 + ph - 60, h = 1330; txt("AU MOMENT DE", CX, 270, 84, "#fff", { k: k - .05 }); txt("PLANIFIER LE PONT", CX, 372, 96, "#ffd34d", { k: k - .15 });
      telephone(x, y, w, h);
      if (k < 1.35) { const sy = mix(60, 456, ease((k - .35) / .6)), P = capture("plan-form", x, y, w, h, 0, sy, 978, 54); cadre(P, R["plan-form:pont"], ROUGE, prog(k, .75, .25)); doigt(P, R["plan-form:bouton"], k - 1.25); }
      else { const im = IMG["plan-refus"]; capture("plan-form", x, y, w, h, 0, -im.height - 40, 978, 54); rr(x, y, w, h, 54, "rgba(14,28,38,.55)"); const z = 1 + .035 * Math.exp(-(k - 1.5) * 4) * (k > 1.5); save(() => { c.translate(x + w / 2, y + 170); c.scale(z, z); c.translate(-x - w / 2, -y - 170); capture("plan-refus", x + 14, y + 18, w - 28, (w - 28) * im.height / im.width, 0, 0, im.width, 26); });
        if (k > 1.55) { rr(x + 4, y + 8, w - 8, 324, 34, null, ROUGE, 12); etiq("LE PONT EST DÉJÀ PRIS.", CX, y + 460, 66, "#fff", ROUGE, { k: k - 1.7 }); etiq("Vous proposez 17 h.", CX, y + 620, 72, "#14202a", "#fff", { k: k - 2.6 }); } }
    } else if (t < 12.05) { /* chacun son tour */
      const k = t - 9.35, hh = mix(14, 17, ease((k - .5) / 1.0)), z = 250 * ease((k - .2) / .7) * (1 - ease((k - 1.0) / .45)), part = ease((k - 1.45) / .5), arr = ease((k - 1.6) / .65); decor(Math.floor(hh), (hh % 1) * 60);
      if (part < 1) voiture(CX + part * 900, SOL - 30 - z, 1.06, ROUGE, { humeur: 1, roue: part * 14, levee: z > 5 }); if (arr > 0) voiture(mix(-300, CX, arr), SOL - 30, 1.06, BLEU, { humeur: 1, roue: arr * 14 }); pont(z); mecano(930, SOL + 60, .95, { tete: -.8, bras: k > 1.5 ? .9 : .15 });
      txt("CHACUN", CX, 300, 150, "#14202a", { k }); txt("SON TOUR.", CX, 450, 150, "#0a7a5a", { k: k - .1 });
    } else { c.fillStyle = "#cfe0e6"; c.fillRect(0, 0, W, H); decor(17, 0); c.fillStyle = "rgba(232,241,245,.93)"; c.fillRect(0, 0, W, SOL); voiture(300, SOL + 70, .95, ROUGE, { humeur: 1 }); voiture(790, SOL + 70, .95, BLEU, { dir: -1, humeur: 1 }); fin(t - 12.05, { clair: true, y: 330 }); }
    fictif();
  } };
})();
