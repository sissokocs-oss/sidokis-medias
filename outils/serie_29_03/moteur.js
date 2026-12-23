/* Moteur de dessin de la série du 29/12 au 03/01 : une image = render(t), sans hasard ni horloge, sur un canevas 1080 × 1920.
   Zone sûre des textes : x de 60 à 965, y de 200 à 1500 ; les décors, eux, remplissent tout l'écran. */
const W = 1080, H = 1920, CX = 512, V = {}, IMG = {};
let c, R;
const INTER = '"Inter Display"', ANTON = 'Anton', ARCHIVO = '"Archivo Black"', MACHINE = '"Anonymous Pro"', ITAL = 'italic 400 Gelasio';
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), ease = x => { x = clamp(x); return x * x * (3 - 2 * x); };
const prog = (t, a, d) => clamp((t - a) / d), mix = (a, b, q) => a + (b - a) * q;
const rebond = x => { x = clamp(x); return 1 + 2.6 * (x - 1) ** 3 + 1.6 * (x - 1) ** 2; };
const tremble = (t, f = 31) => Math.sin(t * f) * .6 + Math.sin(t * f * 1.7 + 1) * .4;
function save(f) { c.save(); f(); c.restore(); }
function rr(x, y, w, h, r, fill, stroke, lw = 6) { c.beginPath(); c.roundRect(x, y, w, h, r); if (fill) { c.fillStyle = fill; c.fill(); } if (stroke) { c.strokeStyle = stroke; c.lineWidth = lw; c.stroke(); } }
function cercle(x, y, r, fill, stroke, lw = 6) { c.beginPath(); c.arc(x, y, Math.max(0, r), 0, 7); if (fill) { c.fillStyle = fill; c.fill(); } if (stroke) { c.strokeStyle = stroke; c.lineWidth = lw; c.stroke(); } }
function poly(pts, fill) { c.beginPath(); pts.forEach((p, i) => i ? c.lineTo(...p) : c.moveTo(...p)); c.closePath(); c.fillStyle = fill; c.fill(); }
function trait(pts, col, lw) { c.beginPath(); pts.forEach((p, i) => i ? c.lineTo(...p) : c.moveTo(...p)); c.strokeStyle = col; c.lineWidth = lw; c.lineCap = c.lineJoin = "round"; c.stroke(); }
function police(f, s, g = 900) { return f.startsWith("italic") ? `italic 400 ${s}px Gelasio` : `${f === ANTON || f === ARCHIVO ? 400 : f === MACHINE ? 700 : g} ${s}px ${f}`; }
/* Texte centré sur x (al = "center"), ligne posée sur son milieu vertical ; k = temps depuis l'apparition (coup d'entrée), a = opacité. */
function txt(s, x, y, size, col, o = {}) {
  const { f = INTER, g = 900, al = "center", k = 9, a = 1, rot = 0, max = 905, ombre = 0 } = o; if (k < 0 || a <= 0) return 0;
  return save(() => {
    c.font = police(f, size, g); const w = c.measureText(s).width; if (w > max) c.font = police(f, Math.floor(size * max / w), g); /* jamais plus large que la zone sûre */
    const q = ease(k / .18), z = o.doux ? 1 : 1.18 - .18 * q; c.globalAlpha *= a * Math.min(1, k / .07 + (o.doux ? 0 : .01));
    c.translate(x, y); c.rotate(rot); c.scale(z, z); c.textAlign = al; c.textBaseline = "middle"; c.fillStyle = col;
    if (ombre) { c.shadowColor = "rgba(0,0,0,.45)"; c.shadowBlur = ombre; c.shadowOffsetY = ombre / 4; } c.fillText(s, 0, o.dy || 0);
  });
}
/* Étiquette pleine derrière un texte. */
function etiq(s, x, y, size, col, fond, o = {}) {
  const k = o.k ?? 9; if (k < 0) return; c.font = police(o.f || INTER, size, o.g || 900); let w = c.measureText(s).width + size * .8; if (w > 920) { size = Math.floor(size * 920 / w); w = 920; } const h = size * 1.45;
  const z = o.fixe ? 1 : rebond(k / .3); save(() => { c.translate(x, y); c.rotate(o.rot || 0); c.scale(z, z); c.shadowColor = "rgba(0,0,0,.35)"; c.shadowBlur = 24; c.shadowOffsetY = 8; rr(-w / 2, -h / 2, w, h, o.r ?? 14, fond); c.shadowColor = "transparent"; txt(s, 0, size * .03, size, col, { f: o.f, g: o.g, max: 930 }); });
}
function bulle(x, y, w, h, lignes, size, o = {}) {
  const k = o.k ?? 9; if (k < 0) return; const z = rebond(k / .28), px = o.px ?? 0; save(() => {
    c.translate(x + px, y + h); c.scale(z, z); c.translate(-px, -h); c.shadowColor = "rgba(0,0,0,.3)"; c.shadowBlur = 26; c.shadowOffsetY = 8;
    c.fillStyle = o.fond || "#fff"; c.beginPath(); c.roundRect(-w / 2, 0, w, h, 44); c.moveTo(px - 34, h - 6); c.lineTo(px + (o.pd ?? 0), h + 62); c.lineTo(px + 34, h - 6); c.fill(); c.shadowColor = "transparent";
    lignes.forEach((s, i) => txt(s, 0, h / 2 + (i - (lignes.length - 1) / 2) * size * 1.18, size, o.col || "#14202a", { g: 800, max: w - 30 }));
  });
}
/* Vraie capture dans un cadre : (sx, sy) = coin haut gauche vu, sw = largeur vue. Rend la conversion capture → écran. */
function capture(nom, x, y, w, h, sx = 0, sy = 0, sw = IMG[nom].width, r = 34) {
  const im = IMG[nom], k = w / sw; save(() => { c.shadowColor = "rgba(0,0,0,.4)"; c.shadowBlur = 46; c.shadowOffsetY = 16; rr(x, y, w, h, r, "#eef2f4"); });
  save(() => { c.beginPath(); c.roundRect(x, y, w, h, r); c.clip(); c.imageSmoothingQuality = "high"; c.drawImage(im, x - sx * k, y - sy * k, im.width * k, im.height * k); });
  return (px, py) => [x + (px - sx) * k, y + (py - sy) * k];
}
function telephone(x, y, w, h) { save(() => { c.shadowColor = "rgba(0,0,0,.5)"; c.shadowBlur = 60; c.shadowOffsetY = 24; rr(x - 22, y - 22, w + 44, h + 44, 74, "#0d1217"); }); rr(x - 22, y - 22, w + 44, h + 44, 74, null, "#3a444d", 4); }
function doigt(P, rect, k) { /* k = temps par rapport au toucher */
  if (k < -.45 || k > .4) return; const [x, y] = P((rect[0] + rect[2]) / 2, (rect[1] + rect[3]) / 2), e = ease((k + .45) / .38);
  if (k >= 0) cercle(x, y, 50 + 120 * k / .4, null, `rgba(20,190,220,${1 - k / .4})`, 12);
  save(() => { c.globalAlpha = e * (k > .25 ? 1 - (k - .25) / .15 : 1); cercle(x + 90 * (1 - e), y + 190 * (1 - e), k < 0 ? 48 : 40, "rgba(20,190,220,.55)", "#fff", 7); });
}
function cadre(P, rect, col, q, m = 10) { if (q <= 0) return; const [x0, y0] = P(rect[0], rect[1]), [x1, y1] = P(rect[2], rect[3]); save(() => { c.globalAlpha *= clamp(q * 2); rr(x0 - m, y0 - m, x1 - x0 + 2 * m, y1 - y0 + 2 * m, 20, null, col, 10); }); }
function fictif(fond = "#14202a", col = "#fff") { rr(CX - 142, 142, 284, 50, 25, fond); txt("Garage fictif", CX, 168, 32, col, { g: 700 }); }
/* Fin commune de Sidokis : logo, signature, offre, adresse. Le fond change avec chaque vidéo. */
function fin(t, o = {}) {
  const { clair = false, url = "sidokis.fr", offre = clair ? "#9a4d00" : "#f5a524", sign = clair ? "#0a7384" : "#3fd8f0", y = 470 } = o, z = .8 + .2 * rebond(t / .32) + .01 * t;
  save(() => { c.translate(CX, y + 130); c.scale(z, z); c.shadowColor = clair ? "rgba(0,0,0,.25)" : "rgba(255,181,71,.55)"; c.shadowBlur = 90; rr(-390, -145, 780, 290, 92, "#e9eef1"); c.shadowColor = "transparent"; c.beginPath(); c.roundRect(-390, -145, 780, 290, 92); c.clip(); c.drawImage(IMG["logo-brut"], -398, -150, 796, 300); });
  txt("Plus simple au quotidien.", CX, y + 385, 74, sign, { f: ITAL, k: t - .12 }); txt("Plus d'argent en fin de mois.", CX, y + 472, 74, sign, { f: ITAL, k: t - .25 });
  txt("30 jours gratuits,", CX, y + 620, 94, offre, { k: t - .45 }); txt("sans engagement", CX, y + 722, 94, offre, { k: t - .55 });
  if (o.avant) txt(o.avant, CX, y + 838, 50, clair ? "#2a3640" : "#dfe6ea", { g: 700, k: t - .7 });
  txt(url, CX, y + (o.avant ? 920 : 880), url.length > 12 ? 68 : 108, clair ? "#14202a" : "#fff", { g: 800, k: t - .7 });
}
/* Voiture dessinée, de profil, nez à droite (dir = 1) ou à gauche (-1) ; y = sol. Aucune marque. */
function voiture(x, y, s, col, o = {}) {
  const { dir = 1, roue = 0, humeur = 0, phare = 0, pen = 0, vitre = "#bfe3ee" } = o; save(() => {
    c.translate(x, y); c.scale(s * dir, s); c.fillStyle = "rgba(0,0,0,.2)"; if (!o.levee) { c.beginPath(); c.ellipse(0, 4, 235, 13, 0, 0, 7); c.fill(); } c.rotate(pen);
    if (phare) { const g = c.createLinearGradient(215, 0, 470, 0); g.addColorStop(0, `rgba(255,236,150,${.75 * phare})`); g.addColorStop(1, "rgba(255,236,150,0)"); poly([[212, -102], [470, -160], [470, -20], [212, -82]], g); }
    c.fillStyle = col; c.beginPath(); c.moveTo(-222, -38); c.quadraticCurveTo(-236, -118, -196, -128); c.lineTo(-150, -134); c.quadraticCurveTo(-112, -206, -66, -210); c.lineTo(44, -210); c.quadraticCurveTo(84, -206, 118, -136); c.quadraticCurveTo(206, -128, 220, -100); c.quadraticCurveTo(230, -60, 222, -38); c.closePath(); c.fill();
    c.fillStyle = "rgba(0,0,0,.16)"; c.fillRect(-224, -62, 448, 24); c.fillStyle = vitre; c.beginPath(); c.moveTo(-122, -136); c.quadraticCurveTo(-94, -190, -62, -194); c.lineTo(-16, -194); c.lineTo(-16, -136); c.closePath(); c.fill(); c.beginPath(); c.moveTo(0, -136); c.lineTo(0, -194); c.lineTo(40, -194); c.quadraticCurveTo(68, -190, 94, -136); c.closePath(); c.fill();
    trait([[-8, -134], [-8, -46]], "rgba(0,0,0,.22)", 4); rr(-52, -118, 32, 9, 4, "rgba(0,0,0,.35)"); rr(184, -112, 34, 22, 9, phare ? "#fff6c4" : "#f4f1e4"); rr(-226, -114, 18, 26, 6, "#e5402f");
    for (const rx of [-134, 134]) { cercle(rx, -38, 48, "#20262b"); save(() => { c.translate(rx, -38); c.rotate(roue); cercle(0, 0, 27, "#c9d2d8"); for (let i = 0; i < 5; i++) { c.rotate(Math.PI * .4); c.fillStyle = "#6d7982"; c.fillRect(-4, -25, 8, 20); } }); }
    if (humeur) { /* sourcils et œil dans la vitre avant : fâché (-1) ou content (1) */ cercle(58, -160, 11, "#14202a"); trait(humeur < 0 ? [[34, -192], [78, -174]] : [[38, -180], [58, -188], [78, -180]], "#14202a", 9); c.beginPath(); humeur < 0 ? c.arc(196, -56, 17, Math.PI + .4, -.4) : c.arc(192, -76, 21, .3, Math.PI - .3); c.strokeStyle = "#14202a"; c.lineWidth = 8; c.stroke(); }
  });
}
function mecano(x, y, s, o = {}) { /* personnage dessiné, casquette et combinaison ; tete = -1 … 1 */
  const { tete = 0, bras = 0, col = "#1d6f8f" } = o; save(() => {
    c.translate(x, y); c.scale(s, s); rr(-46, -120, 40, 120, 10, "#17566f"); rr(6, -120, 40, 120, 10, "#17566f"); rr(-54, -16, 52, 20, 8, "#20262b"); rr(2, -16, 52, 20, 8, "#20262b");
    rr(-58, -262, 116, 160, 34, col); rr(-24, -262, 48, 60, 8, "#e9eef1"); for (const d of [-1, 1]) save(() => { c.translate(54 * d, -240); c.rotate(-d * (.25 + bras * 2.1)); rr(-17, -6, 34, 112, 17, col); cercle(0, 112, 19, "#c98f68"); });
    cercle(tete * 6, -308, 52, "#c98f68"); const d = tete * 20; cercle(-16 + d, -306, 6, "#14202a"); cercle(18 + d, -306, 6, "#14202a"); o.oh ? c.fillRect : 0; if (o.oh) { c.beginPath(); c.ellipse(1 + d, -280, 10, 14, 0, 0, 7); c.fillStyle = "#6b2f1e"; c.fill(); } else trait([[-12 + d, -282], [1 + d, -276], [14 + d, -282]], "#6b2f1e", 5);
    c.fillStyle = "#f5a524"; c.beginPath(); c.arc(tete * 6, -318, 54, Math.PI, 0); c.fill(); rr(tete * 6 + (tete < 0 ? -84 : -10), -326, 94, 16, 8, "#d98a10");
  });
}
function horloge(x, y, r, h, m, o = {}) { cercle(x, y, r, "#fff", o.col || "#20303a", r * .13); for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6; trait([[x + Math.sin(a) * r * .74, y - Math.cos(a) * r * .74], [x + Math.sin(a) * r * .84, y - Math.cos(a) * r * .84]], "#20303a", r * .05); } const A = (h % 12 + m / 60) * Math.PI / 6, B = m * Math.PI / 30; trait([[x, y], [x + Math.sin(A) * r * .45, y - Math.cos(A) * r * .45]], "#20303a", r * .11); trait([[x, y], [x + Math.sin(B) * r * .68, y - Math.cos(B) * r * .68]], "#e5402f", r * .07); cercle(x, y, r * .08, "#20303a"); }
