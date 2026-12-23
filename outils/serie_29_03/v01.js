/* 01/01 : l'argent qui dort. Une forme ronfle sous la couverture ; on tire la couverture ; puis la vraie page du site. */
(() => {
const LIT = 1500;
function nuit(jour = 0) {
  const g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, jour ? "#ffc766" : "#101b45"); g.addColorStop(1, jour ? "#ff9a5c" : "#26367a"); c.fillStyle = g; c.fillRect(0, 0, W, H);
  /* porte de garage et fenêtre */ for (let i = 0; i < 9; i++) { c.fillStyle = jour ? "rgba(255,255,255,.12)" : "rgba(255,255,255,.035)"; c.fillRect(0, 560 + i * 96, W, 88); } save(() => { if (!jour) rr(690, 590, 260, 260, 20, jour ? "#fff2c9" : "#0a1130", jour ? "#fff" : "#4a5cab", 14); if (!jour) cercle(820, 720, 70, jour ? "#ffb52e" : "#fff3c4"); if (!jour) cercle(850, 700, 62, "#0a1130"); if (!jour) trait([[820, 596], [820, 844]], jour ? "#fff" : "#4a5cab", 10); });
  /* pneus empilés */ if (jour) cercle(CX, 430, 420, "rgba(255,244,200,.4)"); else for (let i = 0; i < 3; i++) { rr(20, 1190 - i * 74, 190, 68, 30, "#1a2030"); rr(50, 1214 - i * 74, 130, 10, 5, "#39425c"); } c.fillStyle = jour ? "#a05a3c" : "#1a2657"; c.fillRect(0, jour ? 1700 : 1570, W, 400);
}
function billet(x, y, s, nom, col, t, o = {}) { /* billet inventé, avec un visage : dort (o.eveil = 0) ou se réveille */
  const r = Math.sin(t * 2.6 + x) * .02; save(() => { c.translate(x, y); c.rotate((o.rot || 0) + r); c.scale(s, s * (1 + .02 * Math.sin(t * 2.6 + x))); c.shadowColor = "rgba(0,0,0,.35)"; c.shadowBlur = 20; rr(-128, -190, 256, 380, 22, col); c.shadowColor = "transparent"; rr(-112, -174, 224, 348, 14, null, "rgba(255,255,255,.65)", 6); txt("€", 0, 92, 130, "rgba(255,255,255,.92)", {}); const e = o.eveil || 0;
    for (const d of [-46, 46]) if (e) { cercle(d, -70, 24, "#fff"); cercle(d + 4, -68, 12, "#14202a"); } else { c.beginPath(); c.arc(d, -78, 22, .3, Math.PI - .3); c.strokeStyle = "#14202a"; c.lineWidth = 8; c.lineCap = "round"; c.stroke(); } c.beginPath(); e ? c.arc(0, -36, 24, .2, Math.PI - .2) : c.ellipse(0, -22, 13, 10 + 6 * Math.sin(t * 2.6), 0, 0, 7); c.fillStyle = "#14202a"; c.fill();
    if (!e) { poly([[-100, -176], [90, -182], [-150, -300]], "#e5402f"); cercle(-150, -300, 24, "#fff"); rr(-112, -196, 214, 36, 18, "#fff"); } });
}
function zzz(t, x, y) { for (let i = 0; i < 4; i++) { const p = (t * .42 + i / 4) % 1; save(() => { c.globalAlpha = Math.sin(p * Math.PI); txt("Z", x + p * 190 + Math.sin(p * 7) * 26, y + 40 - p * 270, 70 + p * 110, "#ffd34d", { rot: .2 * Math.sin(p * 6) }); }); } }
function lit() { rr(40, 1130, 70, 600, 20, "#8a5a34"); rr(940, 1250, 60, 480, 20, "#8a5a34"); rr(60, 1500, 920, 170, 20, "#a06b40"); rr(90, 1400, 860, 130, 40, "#f2f4fb"); }
function couverture(q, t) { /* q : 0 = tout couvert, 1 = tirée en bas à droite */ const b = Math.sin(t * 2.6) * 16; save(() => { c.translate(q * 560, q * q * 900); c.rotate(q * .5); c.shadowColor = "rgba(0,0,0,.35)"; c.shadowBlur = 30; const g = c.createLinearGradient(0, 960, 0, 1600); g.addColorStop(0, "#5f7bff"); g.addColorStop(1, "#3a52c9"); c.fillStyle = g; c.beginPath(); c.moveTo(80, 1610); c.quadraticCurveTo(90, 1110 - b, 270, 1060 - b); c.quadraticCurveTo(400, 1000 - b, 512, 1050 - b * 1.2); c.quadraticCurveTo(660, 985 - b, 780, 1070 - b); c.quadraticCurveTo(940, 1130, 960, 1610); c.closePath(); c.fill(); c.shadowColor = "transparent"; c.clip(); for (let i = 0; i < 6; i++) for (let j = 0; j < 5; j++) { c.fillStyle = (i + j) % 2 ? "rgba(255,255,255,.10)" : "rgba(255,211,77,.16)"; c.fillRect(70 + i * 152, 980 + j * 130 - b * .6, 144, 122); } }); }
const TROIS = [[250, "#2f9e6b"], [512, "#c77d1a"], [774, "#a8488f"]];
V[1] = {
  nom: "2027-01-01-chut-ca-dort", duree: 14.6,
  sons: { ambiance: "berceuse", ev: [[.5, "ronfle"], [1.9, "ronfle"], [3.0, "souffle"], [3.35, "boum"], [6.2, "clic"], [6.7, "clic"], [7.2, "clic"], [7.7, "clic"], [8.2, "clic"], [8.95, "clic"], [9.15, "caisse"], [11.6, "reveil", .9]] },
  render(t) {
    if (t < 5.7) {
      nuit(); const q = ease((t - 2.95) / .55), k = t - 3.3; c.save(); c.translate(0, -125); lit(); if (q > 0) TROIS.forEach(([x, col], i) => billet(x, 1250 + (i % 2) * 24, 1.02, "", col, t, { rot: (i - 1) * .06 })); if (q < 1) couverture(q, t); zzz(t + .9, 600, 1010); c.restore();
      if (t < 3.3) { txt("CHUT…", CX, 300, 190, "#ffd34d", { a: 1 - prog(t, 3.05, .2) }); txt("Ça dort dans", CX, 445, 88, "#fff", { a: 1 - prog(t, 3.05, .2) }); txt("votre garage.", CX, 540, 88, "#fff", { a: 1 - prog(t, 3.05, .2) }); }
      else { txt("C'EST VOTRE", CX, 300, 128, "#fff", { k }); txt("ARGENT.", CX, 450, 178, "#ffd34d", { k: k - .1 }); [["Facture", "pas payée"], ["Voiture finie,", "pas facturée"], ["Pièce", "oubliée"]].forEach(([a, b], i) => { const j = k - .5 - i * .35; if (j > 0) { const z = rebond(j / .28), x = [206, 512, 818][i]; save(() => { c.translate(x, 1475); c.scale(z, z); rr(-146, -62, 292, 124, 16, "#fff"); txt(a, 0, -24, 40, "#14202a", { g: 800, max: 284 }); txt(b, 0, 26, 40, "#b4500a", { g: 800, max: 284 }); }); } }); }
    } else if (t < 11.55) {
      const k = t - 5.7; nuit(); c.fillStyle = "rgba(8,14,40,.35)"; c.fillRect(0, 0, W, H); const y = 500 + 1500 * (1 - rebond(k / .4)), x = 122, w = 780, h = 1390; telephone(x, y, w, h);
      if (k < 3.3) { txt("COMBIEN DORT", CX, 270, 104, "#fff", { k }); txt("CHEZ VOUS ?", CX, 385, 116, "#ffd34d", { k: k - .1 }); const n = k < .5 ? 0 : Math.min(5, 1 + Math.floor((k - .5) / .5)), sy = [0, 0, 420, 700, 1000, 1060][n], prev = [0, 0, 0, 420, 700, 1000][n], q = n ? ease((k - .5 - (n - 1) * .5) / .3) : 0; const P = capture("calc" + n, x, y, w, h, -45, mix(prev, sy, q) - 40, 1092, 54); doigt(P, R["calc0:bouton"], k - 3.2); }
      else { const j = k - 3.3; txt("EXEMPLE :", 250, 290, 72, "#fff", { k: j, max: 380 }); txt("3 110 €", 700, 285, 140 * (1 + .12 * Math.exp(-j * 5)), "#ffd34d", { k: j - .05, max: 520 }); txt("Et chez vous ?", CX, 410, 88, "#fff", { k: j - .9 }); const P = capture("calc-res", x, y, w, h, 0, 0, 1002, 54); cadre(P, [60, 226, 480, 380], "#ffd34d", prog(j, .25, .25), 2); }
    } else { const k = t - 11.55; nuit(1); const s = Math.abs(Math.sin(k * 9)) * 46 * Math.exp(-k * .7); TROIS.forEach(([x, col], i) => billet(x, 1690 - s * (i % 2 ? .6 : 1), .82, "", col, t, { eveil: 1, rot: (i - 1) * .08 })); fin(k, { clair: true, offre: "#8a1f0f", sign: "#173a8a", y: 290, avant: "Le calcul gratuit, sans inscription :", url: "sidokis.fr/argent-qui-dort" }); }
    fictif("#fff", "#14202a");
  } };
})();
