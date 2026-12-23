/* 31/12 : l'inventaire. Le spectateur compte avec le garagiste… puis le téléphone sonne. */
(() => {
const COL = 5, LIG = 11, BW = 186, BH = 148, X0 = 36, Y0 = 48, TON = ["#c98d4e", "#d49b5c", "#bd8144", "#cf9455"], ROUGE = "#e5402f";
const NB = t => t < 0 ? 0 : Math.min(37, Math.floor(1 + t * 4.2 + t * t * 2.1)); /* 1, 2, 3… de plus en plus vite */
function rayon(n, sonne, t) {
  c.fillStyle = "#26323a"; c.fillRect(0, 0, W, H); const s = sonne ? tremble(t, 70) * 7 : 0;
  for (let l = 0; l < LIG; l++) { const y = Y0 + l * 170; c.fillStyle = "#53646f"; c.fillRect(0, y + BH, W, 22); c.fillStyle = "#3d4c56"; c.fillRect(0, y + BH + 16, W, 6);
    for (let i = 0; i < COL; i++) { const id = (l - 3) * COL + i + 1, x = X0 + i * 204 + s, vu = id > 0 && id <= n, neuf = id === n, z = neuf ? 7 : 0; save(() => { if (neuf) { c.shadowColor = "#ffe27a"; c.shadowBlur = 40; } rr(x - z, y - z + 8, BW + 2 * z, BH - 8 + z, 8, vu ? "#ffd34d" : TON[(l * 3 + i * 7) % 4]); }); c.fillStyle = "rgba(255,255,255,.28)"; c.fillRect(x + BW / 2 - 13, y + 8, 26, BH - 8); rr(x + 16, y + 92, 66, 38, 4, "#f4efe4"); c.fillStyle = "#8a8272"; c.fillRect(x + 24, y + 102, 48, 5); c.fillRect(x + 24, y + 114, 34, 5); if (vu) trait([[x + 118, y + 104], [x + 136, y + 122], [x + 166, y + 84]], "#0a7a5a", 13); } }
  for (const x of [8, W - 22]) { c.fillStyle = "#6b7d88"; c.fillRect(x, 0, 14, H); }
}
function pancarte(l1, l2, k, col = "#14202a", fond = "#fff") { save(() => { c.shadowColor = "rgba(0,0,0,.5)"; c.shadowBlur = 40; c.shadowOffsetY = 14; rr(50, 214, 924, 300, 26, fond); }); txt(l1, CX, 298, 90, "#14202a", { f: ARCHIVO, k, max: 880 }); txt(l2, CX, 420, 104, col, { f: ARCHIVO, k: k - .08, max: 880 }); }
function compteur(s, z = 1, fond = "#14202a", col = "#ffd34d") { save(() => { c.translate(CX, 1090); c.scale(z, z); c.shadowColor = "rgba(0,0,0,.6)"; c.shadowBlur = 60; cercle(0, 0, 226, fond, "#fff", 12); c.shadowColor = "transparent"; txt(s, 0, 8, 250, col, { f: ARCHIVO }); }); }
V[31] = {
  nom: "2026-12-31-j-en-etais-a-combien", duree: 14.8,
  sons: { ambiance: "compte", ev: [[2.95, "sonnerie", .8], [3.95, "sonnerie", .5], [4.75, "vide"], [7.35, "ding"], [8.6, "chute"], [9.5, "boum"], [10.3, "clic"], [10.8, "clic"], [12.35, "boum"]], compte: t => NB(t) },
  render(t) {
    if (t < 2.95) { const n = NB(t), e = Math.exp(-((t * 4.2 + t * t * 2.1) % 1) * 5); rayon(n, 0, t); pancarte("31 DÉCEMBRE :", "ON COMPTE TOUT.", 9, "#b4500a"); compteur(String(n), 1 + .07 * e); }
    else if (t < 4.75) { const k = t - 2.95; rayon(37, 1, t); c.fillStyle = "rgba(10,18,24,.5)"; c.fillRect(0, 0, W, H); pancarte("DRIIING !", "« ELLE EST PRÊTE ? »", k, ROUGE); const v = tremble(t, 85) * .09; save(() => { c.translate(CX, 1050); c.rotate(v); for (let i = 1; i < 4; i++) { const p = (t * 2.2 + i / 3) % 1; cercle(0, 0, 250 + p * 260, null, `rgba(255,255,255,${.6 * (1 - p)})`, 12); } telephone(-180, -330, 360, 660); rr(-180, -330, 360, 660, 54, "#12804f"); txt("Un client", 0, -200, 62, "#fff", { g: 800 }); txt("appel entrant", 0, -132, 40, "#c9f0dc", { g: 600 }); cercle(0, 20, 78, "#fff"); cercle(0, 0, 28, "#12804f"); c.beginPath(); c.ellipse(0, 62, 46, 30, 0, Math.PI, 0); c.fillStyle = "#12804f"; c.fill(); cercle(-88, 232, 52, ROUGE); cercle(88, 232, 52, "#22c275"); }); }
    else if (t < 9.4) { const k = t - 4.75, retombe = t > 8.55, n = retombe ? Math.max(0, Math.round(37 * (1 - (t - 8.55) / .45))) : (t > 7.3 ? 37 : 0); rayon(n, 0, t); if (t < 7.3) { c.fillStyle = "rgba(10,18,24,.45)"; c.fillRect(0, 0, W, H); }
      if (t < 7.3) { pancarte("J'EN ÉTAIS", "À COMBIEN ?", k); compteur("?", 1 + .05 * Math.sin(k * 6)); etiq("Et vous, vous avez suivi ?", CX, 1420, 62, "#14202a", "#ffd34d", { k: k - .8 }); if (k > 1.2) { rr(172, 1510, 680, 22, 11, "rgba(255,255,255,.35)"); rr(172, 1510, 680 * (1 - prog(k, 1.2, 1.35)), 22, 11, "#ffd34d"); } }
      else if (!retombe) { pancarte("BRAVO SI VOUS", "AVIEZ 37.", t - 7.3, "#0a7a5a"); compteur("37", 1 + .1 * Math.exp(-(t - 7.3) * 5), "#0a7a5a", "#fff"); }
      else { pancarte("LUI, IL", "RECOMMENCE.", t - 8.55, ROUGE); compteur(String(n), 1); } }
    else if (t < 12.3) { const k = t - 9.4; rayon(0, 0, t); c.fillStyle = "rgba(255,247,224,.94)"; c.fillRect(0, 0, W, H); txt("OU ALORS :", CX, 280, 92, "#14202a", { f: ARCHIVO, k }); txt("quelques références", CX, 385, 82, "#b4500a", { k: k - .12, g: 900 }); txt("par jour.", CX, 474, 82, "#b4500a", { k: k - .18, g: 900 });
      const y = 570 + 1300 * (1 - rebond((k - .1) / .4)), w = 880, x = 72; if (k < 1.55) { const nom = k < .85 ? "cpt0" : "cpt1", h = 880; const P = capture(nom, x, y, w, h, 0, mix(0, 790, ease((k - .95) / .3)), 942); if (nom === "cpt1") doigt(P, R["cpt1:bouton"], k - 1.45); }
      else { capture("cpt2", x, 590, w, w * 240 / 1010, 41, 268, 1010); const P = capture("cpt2", x, 850, w, w * 470 / 1010, 41, 1008, 1010); cadre(P, [84, 1296, 1010, 1366], ROUGE, prog(k, 1.8, .25), 4); etiq("Il en manque une. C'est noté.", CX, 1375, 62, "#fff", "#14202a", { k: k - 2.0 }); } }
    else { const k = t - 12.3; rayon(37, 0, t); c.fillStyle = "rgba(255,247,224,.95)"; c.fillRect(0, 0, W, H); fin(k, { clair: true, offre: "#b4500a", y: 330 }); etiq("Bon réveillon !", CX, 1420, 62, "#14202a", "#ffd34d", { k: k - .95 }); }
    fictif();
  } };
})();
