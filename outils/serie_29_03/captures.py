"""Captures RÉELLES pour les vidéos du 29/12/2026 au 03/01/2027 (garage FICTIF, base jetable, 127.0.0.1:8887).
Usage : python3 captures.py <dossier de sortie>
Logiciel lu dans /home/claude/doxis (mêmes données de départ que outils/serie_25_28/captures.py) ; page « argent-qui-dort » lue dans
/home/claude/wt-int. Rien n'est retouché à l'écran (seul l'en-tête du site, qui suit le défilement, reste en haut). Serveurs arrêtés par leur PID, bases effacées à la fin."""
from __future__ import annotations
import json, os, secrets, shutil, subprocess, sys, tempfile, time, urllib.request
from datetime import datetime, timedelta
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "serie_25_28"))
import captures as serie25                                                    # noqa: E402

ROOT, SITE, PORT = Path("/home/claude/doxis"), Path("/home/claude/wt-int"), 8887
BASE = f"http://127.0.0.1:{PORT}"
CLAVIER = "*{caret-color:transparent!important;scroll-behavior:auto!important;animation:none!important;transition:none!important}"


def seed(password: str) -> dict:
    serie25.seed(password)
    from sqlalchemy import select
    from app.db import SessionLocal
    from app.models import (BillingDocument, BillingLine, Mechanic, PartStockItem, Vehicle, WorkOrder, WorkshopBay, WorkshopTask,
                            WorkshopTaskMechanic)
    from app.services.billing import create_order_document
    with SessionLocal() as db:
        return _suite(db, select, BillingDocument, BillingLine, Mechanic, PartStockItem, Vehicle, WorkOrder, WorkshopBay, WorkshopTask,
                      WorkshopTaskMechanic, create_order_document)


def _suite(db, select, BillingDocument, BillingLine, Mechanic, PartStockItem, Vehicle, WorkOrder, WorkshopBay, WorkshopTask,
           WorkshopTaskMechanic, create_order_document) -> dict:
    now = datetime.utcnow(); vs = db.scalars(select(Vehicle).order_by(Vehicle.id)).all()
    # 1. le pont 1 est déjà pris le mardi 29 décembre à 14 h
    pont = db.scalars(select(WorkshopBay).where(WorkshopBay.name == "Pont 1")).first()
    if not pont: pont = WorkshopBay(name="Pont 1"); db.add(pont); db.flush()
    mecs = db.scalars(select(Mechanic).where(Mechanic.active.is_(True), Mechanic.workshop_capacity.is_(True)).order_by(Mechanic.id)).all()
    jour = datetime(2026, 12, 29, 14, 0)
    t = WorkshopTask(title="Distribution", scheduled_start=jour, duration_minutes=180, bay_id=pont.id, bay_name="Pont 1", mechanic_id=mecs[0].id)
    db.add(t); db.flush(); db.add(WorkshopTaskMechanic(task_id=t.id, mechanic_id=mecs[0].id))
    # 2. un chiffre oublié : 15 480 km saisis, 151 200 km connus
    v = vs[7]; v.mileage_km = 151200
    faux = WorkOrder(vehicle_id=v.id, client_id=v.client_id, status="received", customer_request="Vidange", mileage_in_km=15480, created_at=now)
    db.add(faux); db.flush()
    # 3. trois références à compter
    for sku, label, qty, loc, cost in (("FH-104", "Filtre à huile", 7, "A1", 620), ("PLQ-210", "Plaquettes avant", 5, "A1", 2850), ("AMP-H7", "Ampoule H7", 12, "A2", 310)):
        db.add(PartStockItem(sku=sku, label=label, quantity_on_hand=qty, reorder_threshold=1, sale_price_cents=cost * 2, unit_cost_cents=cost,
                             unit_cost_basis="ht", location=loc, reference_origin="manual", reference_status="provisional"))
    # 4. un devis à faire accepter ; 5. trois factures ouvertes pour le relevé
    dv = WorkOrder(vehicle_id=vs[2].id, client_id=vs[2].client_id, status="received", customer_request="Freins avant", created_at=now)
    db.add(dv); db.flush()
    db.add(BillingLine(work_order_id=dv.id, line_type="labor", description="Main-d’œuvre : freins avant", quantity=1.5, unit_price_cents=6500))
    db.add(BillingLine(work_order_id=dv.id, line_type="part", description="Disques et plaquettes avant", quantity=1, unit_price_cents=14500)); db.commit()
    devis, _ = create_order_document(db, dv.id, document_type="quote", tax_rate="20"); db.commit()
    factures = []
    for vi, prix in ((1, 23700), (4, 23700), (5, 17500)):
        wo = WorkOrder(vehicle_id=vs[vi].id, client_id=vs[vi].client_id, status="done", customer_request="Révision", created_at=now - timedelta(days=9))
        db.add(wo); db.flush(); db.add(BillingLine(work_order_id=wo.id, line_type="labor", description="Main-d’œuvre : révision", quantity=1, unit_price_cents=prix)); db.commit()
        d, _ = create_order_document(db, wo.id, document_type="invoice", tax_rate="20"); db.commit()
        factures.append({"numero": d.number, "total": d.total_cents, "client": vs[vi].client.display_name})
    return {"pont": pont.id, "mecs": [[m.id, m.display_name] for m in mecs], "km": faux.id, "devis": devis.id, "factures": factures,
            "plaque": v.registration, "client_devis": vs[2].client.display_name, "total_devis": devis.total_cents}


def attendre(url):
    for _ in range(60):
        try: urllib.request.urlopen(url, timeout=2); return
        except Exception: time.sleep(1)
    raise SystemExit("serveur muet")


class Prise:
    def __init__(self, out): self.out, self.rects = out, {}
    def __call__(self, pg, sel, nom, marques=(), pad=0, haut=None):
        q = pg.locator(sel).first; q.evaluate("e=>e.scrollIntoView({block:'start'})"); pg.wait_for_timeout(200)
        k = pg.evaluate("devicePixelRatio"); sy = pg.evaluate("scrollY"); b = q.bounding_box()
        o = {"x": max(0, b["x"] - pad), "y": b["y"] + sy - pad, "width": min(b["width"] + 2 * pad, 390), "height": (haut or b["height"]) + 2 * pad}
        for cle, s in marques:
            m = pg.locator(s).first.bounding_box()
            self.rects[f"{nom}:{cle}"] = [round(k * z) for z in (m["x"] - o["x"], m["y"] + sy - o["y"], m["x"] - o["x"] + m["width"], m["y"] + sy - o["y"] + m["height"])]
        pg.screenshot(path=str(self.out / f"{nom}.png"), full_page=True, clip=o)


def logiciel(password, out, info, S):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--lang=fr-FR"], env={**os.environ, "LANG": "fr_FR.UTF-8", "LANGUAGE": "fr"})
        c = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=3, is_mobile=True, has_touch=True, locale="fr-FR", timezone_id="Europe/Paris")
        g = c.new_page(); g.goto(BASE + "/login"); g.fill("input[name=username]", "direction"); g.fill("input[name=password]", password)
        g.press("input[name=password]", "Enter"); g.wait_for_load_state("networkidle")
        def pret(): g.add_style_tag(content=serie25.HIDE + CLAVIER); g.wait_for_load_state("networkidle"); g.wait_for_timeout(250)
        def go(x): g.goto(BASE + x); pret()
        # 1. planning : le pont est refusé
        go("/workshop?day=2026-12-29"); f = "form.premium-form[action='/workshop/tasks'] "
        g.fill(f + "input[name=title]", "Plaquettes avant"); g.fill(f + "input[name=scheduled_start]", "2026-12-29T14:00"); g.check(f + f"input[name=mechanic_ids][value='{info['mecs'][1][0]}']")
        g.select_option(f + "select[name=bay_id]", str(info["pont"])); S(g, f, "plan-form", [("bouton", f + ">button"), ("pont", f + "select[name=bay_id]")], 6)
        g.click(f + ">button"); pret(); S(g, "[data-plan-refusal]", "plan-refus")
        # 2. kilométrage
        go(f"/work-orders/{info['km']}"); m = "#mileage"; S(g, m, "km", [("faux", m + " p strong"), ("connu", m + " p strong >> nth=1"), ("champ", m + " input[name=mileage_in_km]"), ("bouton", m + " button.primary-button")])
        # 3. comptage
        go("/purchasing/inventaire?emplacement=A1"); S(g, "#saisie-comptage .table-panel", "cpt0")
        for sku, n in (("FH-104", "7"), ("PLQ-210", "4")): g.fill(f"tr[data-count-item='{sku}'] input[name^=counted_]", n)
        S(g, "#saisie-comptage", "cpt1", [("bouton", "#saisie-comptage>button")] + [(s, f"tr[data-count-item='{s}']") for s in ("FH-104", "PLQ-210")])
        g.click("#saisie-comptage>button"); pret(); S(g, "#resultat-comptage", "cpt2", [("ligne", "#resultat-comptage tbody tr >> nth=1")])
        # 4. accord donné par téléphone
        go(f"/billing/{info['devis']}"); g.evaluate("document.querySelectorAll('#quote-answer details').forEach(d=>d.open=true)"); g.wait_for_timeout(200)
        S(g, "#quote-answer form", "oui0", [("oui", "#quote-answer button[value=accepted]"), ("canal", "#quote-answer select[name=channel]")])
        g.click("#quote-answer button[value=accepted]"); pret(); S(g, ".plain-language-note:has([data-quote-answer-channel])", "oui1", [("titre", "[data-quote-answer-channel]")])
        # 5. relevé bancaire
        F = info["factures"]; e = lambda c: f"{c / 100:.2f}".replace(".", ",")
        rel = out / "releve.csv"; rel.write_text("Date;Libellé;Montant\n" + f"22/12/2026;VIR SEPA DUPONT MARIE {F[1]['numero']};{e(F[1]['total'])}\n22/12/2026;PRLV FOURNISSEUR PIECES;-412,30\n", encoding="utf-8")
        go("/billing/banque"); g.set_input_files("input[name=releve]", str(rel)); g.click("[data-bank-statement-upload] button"); pret()
        r = "tr[data-bank-line]"; S(g, r, "vir0", [("bouton", r + " button"), ("coche", r + " input[type=checkbox]"), ("statut", r + " [data-bank-status]"), ("choix", r + " select"), ("montant", r + " td:nth-child(2)")])
        S.rects["vir0:numero"] = g.evaluate("""([s,n])=>{const l=document.querySelector(s),b=l.getBoundingClientRect(),t=l.querySelector('.table-sub').firstChild,r=document.createRange(),i=t.data.indexOf(n);
            r.setStart(t,i);r.setEnd(t,i+n.length);const q=r.getBoundingClientRect();return [q.left-b.left,q.top-b.top,q.right-b.left,q.bottom-b.top].map(v=>Math.round(v*devicePixelRatio))}""", [r, F[1]["numero"]])
        g.check(r + " input[type=checkbox]"); S(g, r, "vir1"); g.click(r + " button"); pret(); S(g, "[data-bank-statement-message]", "vir2"); S(g, r, "vir3")
        b.close()


def site(out, S):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--lang=fr-FR"])
        g = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=3, is_mobile=True, has_touch=True, locale="fr-FR", bypass_csp=True).new_page()
        g.goto(BASE + "/argent-qui-dort"); g.add_style_tag(content=CLAVIER + "header{position:static!important}"); g.wait_for_load_state("networkidle"); S(g, ".section-calcul .wrap", "calc-page", haut=700)
        ids = ["c-impayes", "c-voitures", "c-facture", "c-pieces", "c-prix"]; m = [(i, f"#{i}") for i in ids] + [("bouton", "#calcul button")]
        S(g, "#calcul", "calc0", m)
        for n, (i, v) in enumerate(zip(ids, ("1 850", "3", "420", "4", "35")), 1): g.fill(f"#{i}", v); S(g, "#calcul", f"calc{n}", m)
        g.click("#calcul button"); g.wait_for_timeout(400); S(g, "#calcul-resultat", "calc-res", [("dort", "#r-dort"), ("perdu", "#r-perdu")]); b.close()


def main() -> int:
    if sys.argv[-1] == "--seed-only": print(json.dumps(seed(os.environ["CAPTURES_PASSWORD"]))); return 0
    out = Path(sys.argv[1]).resolve(); out.mkdir(parents=True, exist_ok=True); data = tempfile.mkdtemp(prefix="sidokis-serie29-"); password = "Essai-" + secrets.token_urlsafe(12)
    env = {**os.environ, "GARAGE_ERP_DATA_DIR": data, "TZ": "Europe/Paris", "PYTHONPATH": str(ROOT), "PYTHONDONTWRITEBYTECODE": "1", "DOXIS_VEHICLE_DATA_OFFLINE": "1"}
    env.pop("DOXIS_CLOUD_INSTANCE", None); S = Prise(out); srv = None
    def lancer(app, cwd, e, sante):
        s = subprocess.Popen([sys.executable, "-m", "uvicorn", app, "--host", "127.0.0.1", "--port", str(PORT)], cwd=cwd, env=e, stdout=subprocess.DEVNULL, stderr=open(out / "serveur.log", "a"))
        try: attendre(BASE + sante)
        except BaseException: s.terminate(); raise
        return s
    try:
        r = subprocess.run([sys.executable, __file__, "--seed-only"], cwd=data, env={**env, "CAPTURES_PASSWORD": password}, capture_output=True, text=True)
        if r.returncode: print(r.stderr[-3000:]); return 1
        info = json.loads(r.stdout.strip().splitlines()[-1]); print(info); (out / "info.json").write_text(json.dumps(info, ensure_ascii=False))
        srv = lancer("app.main:app", ROOT, env, "/api/health"); logiciel(password, out, info, S); srv.terminate(); srv.wait(timeout=15)
        srv = lancer("vitrine.server:app", SITE, {**env, "PYTHONPATH": str(SITE), "VITRINE_DATA_DIR": data + "/vitrine"}, "/argent-qui-dort"); site(out, S)
        (out / "rects.json").write_text(json.dumps(S.rects, indent=1)); print("ok"); return 0
    finally:
        if srv and srv.poll() is None:
            srv.terminate()
            try: srv.wait(timeout=15)
            except subprocess.TimeoutExpired: srv.kill()
        shutil.rmtree(data, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
