/* 30/12 : jeu « trouvez l'erreur » sur un ordre de réparation papier, cinq secondes au chronomètre. */
(() => {
const ROUGE = "#d8261c", L = [["Véhicule", "Citadine CT-664-RJ"], ["Dernier passage", "12/03/2026"], ["Kilométrage ce jour-là", "151 200 km"], ["Passage du jour", "30/12/2026"], ["Kilométrage du jour", "15 480 km"], ["Demande", "Vidange + filtre"]];
const YL = i => 760 + i * 118;
function etabli() { c.fillStyle = "#b9824f"; c.fillRect(0, 0, W, H); for (let i = 0; i < 9; i++) { c.fillStyle = i % 2 ? "#b27a47" : "#bf8956"; c.fillRect(0, i * 220, W, 214); c.fillStyle = "rgba(80,45,15,.35)"; c.fillRect(0, i * 220 + 214, W, 6); for (let j = 0; j < 4; j++) trait([[j * 330 + i * 47 % 200, i * 220 + 60 + j * 30], [j * 330 + 190 + i * 47 % 200, i * 220 + 66 + j * 30]], "rgba(90,50,20,.18)", 4); } }
function cle(x, y, s, a) { save(() => { c.translate(x, y); c.rotate(a); c.scale(s, s); rr(-20, -230, 40, 420, 16, "#8c979e"); rr(-9, -200, 18, 360, 8, "#a9b4bb"); cercle(0, -250, 62, "#8c979e"); poly([[-28, -330], [28, -330], [22, -244], [-22, -244]], "#b27a47"); cercle(0, 205, 52, "#8c979e"); cercle(0, 205, 27, "#b27a47"); }); }
function papier(t) {
  save(() => { c.translate(CX + 8, 1000); c.rotate(-.012); c.translate(-CX - 8, -1000); c.shadowColor = "rgba(0,0,0,.45)"; c.shadowBlur = 50; c.shadowOffsetY = 20; c.fillStyle = "#fffdf4"; c.fillRect(50, 590, 940, 940); c.shadowColor = "transparent"; c.fillStyle = "#1f4e79"; c.fillRect(50, 590, 940, 92); txt("ORDRE DE RÉPARATION", 90, 638, 50, "#fff", { al: "left", g: 800 });
    L.forEach(([a, b], i) => { txt(a, 90, YL(i) - 22, 34, "#5b6b78", { al: "left", g: 600 }); txt(b, 90, YL(i) + 24, 62, "#16243a", { al: "left", f: MACHINE }); c.fillStyle = "#c9d6e2"; c.fillRect(90, YL(i) + 62, 860, 3); });
    rr(90, 1458, 330, 54, 8, null, "#c9d6e2", 3); txt("Signature client", 106, 1486, 28, "#8796a3", { al: "left", g: 600 }); trait([[270 + 50, 1494], [345, 1468], [360, 1500], [380, 1470], [404, 1492]], "#23408a", 5); });
}
function loupe(x, y) { save(() => { c.shadowColor = "rgba(0,0,0,.4)"; c.shadowBlur = 24; trait([[x + 92, y + 92], [x + 190, y + 190]], "#2a3238", 40); c.shadowColor = "transparent"; cercle(x, y, 122, "rgba(160,215,235,.22)", "#2a3238", 22); trait([[x - 70, y - 40], [x - 40, y - 72]], "rgba(255,255,255,.9)", 12); }); }
function rond(q) { if (q <= 0) return; c.beginPath(); for (let i = 0; i <= 60 * q; i++) { const a = -2.5 + i / 60 * 6.9, x = 275 + Math.cos(a) * (238 + i * .3), y = YL(4) + 24 + Math.sin(a) * (54 + i * .12); i ? c.lineTo(x, y) : c.moveTo(x, y); } c.strokeStyle = ROUGE; c.lineWidth = 13; c.lineCap = "round"; c.stroke(); }
V[30] = {
  nom: "2026-12-30-trouvez-l-erreur", duree: 13.6,
  sons: { ambiance: "suspense", ev: [[0, "tic"], [1, "tic"], [2, "tic"], [3, "tic"], [4, "tic"], [4.5, "tic"], [5.0, "gong"], [5.15, "feutre", .45], [6.9, "boum"], [8.6, "pop"], [9.5, "refus"], [11.4, "boum"]] },
  render(t) {
    if (t < 8.45) {
      etabli(); cle(1010, 330, .9, .5); cle(90, 1720, .95, 1.35); cercle(820, 1690, 66, "#59636a"); cercle(820, 1690, 30, "#b27a47"); papier(t);
      if (t < 5) { txt("TROUVEZ L'ERREUR", 400, 312, 108, "#fff", { f: ANTON, max: 720, ombre: 20 }); txt("Vous avez 5 secondes.", 400, 440, 62, "#fff", { g: 800, max: 720, ombre: 14 });
        const n = 5 - Math.floor(t), k = t % 1; cercle(862, 375, 104, "#fff"); c.beginPath(); c.arc(862, 375, 88, -Math.PI / 2, -Math.PI / 2 + 2 * Math.PI * (1 - t / 5)); c.strokeStyle = t > 3 ? ROUGE : "#f5a524"; c.lineWidth = 24; c.stroke(); txt(String(n), 862, 380, 130 * (1 + .18 * Math.exp(-k * 9)), t > 3 ? ROUGE : "#14202a", { f: ANTON });
        /* la loupe hésite partout sauf sur la bonne ligne */ const pts = [[850, 850], [480, 910], [700, 1130], [420, 1370], [760, 800], [560, 1010]], i = Math.min(4, Math.floor(t)), q = ease((t - i) / .55); loupe(mix(pts[i][0], pts[i + 1][0], q), mix(pts[i][1], pts[i + 1][1], q) + 30);
      } else { const k = t - 5; rond(prog(k, .15, .45));
        if (t < 6.85) { txt("15 480 KM ?", CX, 318, 158, "#fff", { f: ANTON, k, ombre: 20 }); txt("Il manque un chiffre.", CX, 450, 70, "#fff", { g: 800, k: k - .5, ombre: 14 }); }
        else { const j = t - 6.85; txt("LA VOITURE A RAJEUNI DE", CX, 280, 84, "#fff", { f: ANTON, k: j, ombre: 20 }); etiq("135 720 KM", CX, 428, 128, "#fff", ROUGE, { f: ANTON, k: j - .15, rot: -.03 }); } }
    } else if (t < 11.35) {
      const k = t - 8.45; c.fillStyle = "#ffd34d"; c.fillRect(0, 0, W, H); for (let i = 0; i < 14; i++) poly([[i * 180 - 700 + k * 30, H], [i * 180 - 610 + k * 30, H], [i * 180 + 90 + k * 30, 0], [i * 180 + k * 30, 0]], "rgba(255,255,255,.16)");
      txt("SIDOKIS, LUI,", CX, 290, 118, "#14202a", { f: ANTON, k }); txt("L'A VUE.", CX, 445, 158, ROUGE, { f: ANTON, k: k - .12 });
      const y = 570 + 1300 * (1 - rebond(k / .4)), h = 836, P = capture("km", 48, y, 920, h * 1.0, 0, 0, 1092, 36); cadre(P, [22, 192, 1072, 420], ROUGE, prog(k, .9, .3), 6); etiq("Vous corrigez, c'est réglé.", CX, 1492, 62, "#fff", "#14202a", { k: k - 1.7 });
    } else { const k = t - 11.35; c.fillStyle = "#ffd34d"; c.fillRect(0, 0, W, H); for (let i = 0; i < 14; i++) poly([[i * 180 - 620, H], [i * 180 - 530, H], [i * 180 + 170, 0], [i * 180 + 80, 0]], "rgba(255,255,255,.16)"); fin(k, { clair: true, offre: "#b01a12", sign: "#0b5c6b", y: 330 }); etiq("Et vous, en combien de secondes ?", CX, 1420, 54, "#ffd34d", "#14202a", { k: k - .9 }); }
    fictif();
  } };
})();
