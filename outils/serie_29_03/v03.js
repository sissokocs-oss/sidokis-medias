/* 03/01 : écran partagé. Le même virement, deux factures du même montant. En haut à la main, en bas avec Sidokis. */
(() => {
const ROUGE = "#e5402f", VERT = "#0a7a5a", M0 = 880, M1 = 1060;
function facture(x, y, r, nom, num, o = {}) { save(() => { c.translate(x, y); c.rotate(r); c.shadowColor = "rgba(0,0,0,.3)"; c.shadowBlur = 24; c.shadowOffsetY = 8; rr(-206, -150, 412, 300, 12, "#fff"); c.shadowColor = "transparent"; txt("FACTURE …" + num, -180, -108, 34, "#5b6b78", { al: "left", g: 700, max: 380 }); txt(nom, -180, -48, 46, "#14202a", { al: "left", g: 800, max: 380 }); txt("284,40 €", -180, 34, 74, "#14202a", { al: "left", max: 380 }); c.fillStyle = "#d5dde2"; c.fillRect(-180, 92, 360, 8); c.fillRect(-180, 114, 250, 8); if (o.paye > 0) save(() => { c.rotate(-.18); c.globalAlpha = Math.min(1, o.paye * 4); const z = 1.6 - .6 * ease(o.paye / .15); c.scale(z, z); rr(-150, -62, 300, 118, 14, "rgba(255,255,255,.8)", ROUGE, 12); txt("PAYÉE", 0, 0, 84, ROUGE, {}); }); }); }
function haut(t) {
  c.fillStyle = "#e9d9b8"; c.fillRect(0, 0, W, M0); for (let i = 0; i < 12; i++) { c.fillStyle = "rgba(120,80,30,.07)"; c.fillRect(0, i * 80, W, 40); }
  const h = t < 3.1 ? Math.sin(t * 5) : 0, p = t - 3.35; facture(275, 560 - Math.max(0, h) * 26, -.05, "Sophie Girard", "00008", { paye: p }); facture(752, 566 - Math.max(0, -h) * 26, .045, "Nicolas Perrin", "00009");
  if (t < 3.3) { txt("?", 512, 560, 120 + 14 * Math.sin(t * 8), ROUGE, { ombre: 10 }); }
  /* crayon */ if (t < 3.6) { const x = t < 3.1 ? 512 + h * 230 : mix(512, 300, ease((t - 3.1) / .25)); save(() => { c.translate(x, 700); c.rotate(.5); rr(-17, -190, 34, 170, 6, "#f5a524"); poly([[-17, -20], [17, -20], [0, 26]], "#f1d7ab"); poly([[-6, 10], [6, 10], [0, 26]], "#14202a"); rr(-17, -214, 34, 30, 8, "#e5402f"); }); }
  if (t > 6.0) { c.fillStyle = `rgba(229,64,47,${.25 + .15 * Math.sin(t * 12)})`; c.fillRect(0, 0, W, M0); bulle(CX + 40, 470, 820, 236, ["« Vous me relancez ?", "On a payé le 22 ! »"], 74, { k: t - 6.0, px: 230 }); }
  etiq("À LA MAIN", CX, 300, 78, "#fff", "#14202a", { fixe: 1 });
}
function bas(t) {
  c.fillStyle = "#0e2a36"; c.fillRect(0, M1, W, H - M1); const x = 62, w = 900, y = M1 + 150, hh = 640;
  if (t < 1.75) { const h = mix(262, hh, ease((t - 1.4) / .35)); capture("vir0", x, y, w, h, 12, 0, 1062); if (t < 1.4) for (let i = 0; i < 3; i++) cercle(CX - 90 + i * 90, y + 420, 20 + 9 * Math.max(0, Math.sin(t * 9 - i * .9)), "#3fd8f0"); }
  else if (t < 5.0) { const n = t < 3.35 ? "vir0" : "vir1", sy = mix(0, 330, ease((t - 2.65) / .4)), P = capture(n, x, y, w, hh, 12, sy, 1062); if (t < 2.6) cadre(P, R["vir0:numero"], "#f5a524", prog(t, 1.85, .2), 4); if (t < 2.6) cadre(P, [449, 335, 1014, 458], "#f5a524", prog(t, 2.05, .2), 4); doigt(P, R["vir0:coche"], t - 3.35); doigt(P, R["vir0:bouton"], t - 4.75); }
  else { const k = t - 5; const im = IMG.vir2; capture("vir2", x, y + 10, w, w * im.height / im.width, 0, 0, im.width, 30); const z = rebond(k / .3); save(() => { c.translate(CX, y + 400); c.scale(z, z); cercle(0, 0, 124, "#22c275"); trait([[-54, 4], [-14, 46], [60, -44]], "#fff", 26); }); }
  etiq("AVEC SIDOKIS", CX, M1 + 76, 70, "#0e2a36", "#3fd8f0", { fixe: 1 });
}
V[3] = {
  nom: "2027-01-03-c-est-qui-ce-virement", duree: 13.2,
  sons: { ambiance: "groove", ev: [[1.4, "souffle"], [1.85, "pop"], [3.35, "clic"], [3.42, "tampon"], [4.75, "clic"], [5.0, "ding"], [6.0, "refus"], [8.4, "boum"], [10.75, "boum"]] },
  render(t) {
    if (t < 8.4) { save(() => { c.beginPath(); c.rect(0, 0, W, M0 + 20); c.clip(); haut(t); }); bas(t); save(() => { c.shadowColor = "rgba(0,0,0,.45)"; c.shadowBlur = 40; c.fillStyle = "#ffd34d"; c.fillRect(0, M0, W, M1 - M0); }); if (t < 6) { txt("284,40 € REÇUS.", CX, M0 + 52, 78, "#14202a", {}); txt("C'EST QUI ?", CX, M0 + 130, 78, ROUGE, {}); } else { txt("MÊME MONTANT.", CX, M0 + 52, 78, "#14202a", { k: t - 6 }); txt("PAS LE MÊME CLIENT.", CX, M0 + 130, 78, ROUGE, { k: t - 6.4 }); } }
    else if (t < 10.7) { const k = t - 8.4; c.fillStyle = "#ffd34d"; c.fillRect(0, 0, W, H); txt("L'INDICE", CX, 330, 170, "#14202a", { k }); txt("ÉTAIT DANS LE LIBELLÉ.", CX, 490, 74, "#14202a", { k: k - .1 }); const P = capture("vir0", 40, 640, 940, 540, 30, 30, 1010); cadre(P, R["vir0:numero"], ROUGE, prog(k, .45, .3), 8); txt("Pas le nom : le numéro.", CX, 1300, 80, ROUGE, { k: k - .8 }); txt("Sidokis le lit.", CX, 1420, 80, "#14202a", { k: k - 1.15 }); txt("Vous vérifiez, vous validez.", CX, 1530, 62, "#14202a", { k: k - 1.45, g: 800 }); }
    else { c.fillStyle = "#0e2a36"; c.fillRect(0, 0, W, H); c.fillStyle = "#ffd34d"; c.fillRect(0, 1640, W, 280); c.fillStyle = "#e9d9b8"; c.fillRect(0, 0, W, 110); fin(t - 10.7, { y: 400 }); }
    fictif();
  } };
})();
