"""Captures RÉELLES de Sidokis pour les vidéos des 25 au 28/12/2026 (garage FICTIF, base jetable, serveur 127.0.0.1:8881).
Usage : python3 captures.py <dossier de sortie> <dossier des voitures dessinées>
Rien n'est retouché à l'écran ; dans la base jetable seulement : noms sans « (démo) », plaques inventées, aucune marque de voiture
ni d'huile (« Citadine », « Huile moteur »). Serveur arrêté par son PID, base effacée à la fin."""
from __future__ import annotations
import json, os, secrets, shutil, subprocess, sys, tempfile, time, urllib.request
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path("/home/claude/doxis"); PORT = 8881
BASE = f"http://127.0.0.1:{PORT}"
TYPES = ["Citadine", "Berline", "Break", "Familiale", "Utilitaire", "Monospace", "Compacte", "Citadine", "Berline", "Break"]


def seed(password: str) -> dict:
    sys.path[:0] = [str(ROOT), str(ROOT / "tools")]
    import capture_vitrine as cv
    from sqlalchemy import select
    from app.db import SessionLocal, init_db
    from app.models import (BillingDocument, BillingLine, FluidProduct, Mechanic, PartStockItem, User, Vehicle, VehiclePhoto, WorkOrder,
                            WorkshopTask)
    from app.services import demo_garage
    from app.services.billing import create_order_document
    from app.services.public_key_backup import generate_recovery_keypair
    from app.services.security import hash_password
    from app.services.settings import set_settings
    init_db()
    with SessionLocal() as db:
        _code, public_key = generate_recovery_keypair()
        set_settings(db, {**cv.IDENTITY, "backup.public_key": public_key, "backup.key_confirmed": "1", "billing.legal_documents": "1",
                          "company.registration_number": "000000000", "company.tax_identifier": "FR00000000000"})
        db.commit()
        ligne = demo_garage.BillingLine                          # « other » du garage fictif = une pièce : répartition exacte au journal
        demo_garage.BillingLine = lambda **k: ligne(**{**k, "line_type": "part" if k.get("line_type") == "other" else k["line_type"]})
        demo_garage.load_demo(db); db.commit()
        cv.neutralise_demo_marks(db)
        vehicles = db.scalars(select(Vehicle).order_by(Vehicle.id)).all()
        for i, v in enumerate(vehicles):
            v.registration = cv.PLATES[i % len(cv.PLATES)]; v.vin = f"VF1R{i:02d}A0{i + 3}H{652180 + i * 7}"[:17]
            v.make, v.model = TYPES[i % len(TYPES)], ""
            if v.status == "demo": v.status = "provisional"
        for f in db.scalars(select(FluidProduct)).all():
            f.name = "Huile moteur"; f.sale_price_per_l_cents = 1200; f.purchase_price_per_l_cents = 480
        db.query(VehiclePhoto).delete()
        julien = db.scalars(select(Mechanic).where(Mechanic.first_name == "Julien")).first()
        db.add(User(username="direction", display_name="Claire Bernard", role="owner", password_hash=hash_password(password)))
        db.add(User(username="julien", display_name="Julien Martin", role="mechanic", mechanic_id=julien.id, password_hash=hash_password(password)))
        db.commit()
        by_plate = {v.registration: v for v in vehicles}
        # la voiture rayée est celle de la plaque GB-317-TR ; son OR est confié à Julien
        scratched = db.scalars(select(WorkOrder).where(WorkOrder.vehicle_id == by_plate["GB-317-TR"].id)).first()
        for t in db.scalars(select(WorkshopTask).where(WorkshopTask.work_order_id == scratched.id)).all(): t.mechanic_id = julien.id
        # factures du mois : des lignes simples, sans aucun règlement inventé
        disque = PartStockItem(sku="REF-DISQUE", label="Disque de frein avant", quantity_on_hand=6, reorder_threshold=1, sale_price_cents=4900,
                               unit_cost_cents=6200, unit_cost_basis="ht", reference_origin="manual", reference_status="provisional")
        db.add(disque); db.flush()
        now = datetime.utcnow()
        plan = [(2, 9, "Révision", 1.5, [("Filtre à air", 1, 2200, None)]), (3, 15, "Remplacement disque avant", 1.0, [("Disque de frein avant", 2, 4900, disque.id)]),
                (4, 11, "Échappement", 1.2, [("Silencieux arrière", 1, 14500, None)]), (6, 8, "Batterie", 0.5, [("Batterie 70 Ah", 1, 12900, None)])]
        for vi, days, title, hours, parts in plan:
            wo = WorkOrder(vehicle_id=vehicles[vi].id, client_id=vehicles[vi].client_id, status="done", customer_request=title, created_at=now - timedelta(days=days, hours=3))
            db.add(wo); db.flush()
            db.add(BillingLine(work_order_id=wo.id, line_type="labor", description=f"Main-d’œuvre : {title.lower()}", quantity=hours, unit_price_cents=6500))
            for label, qty, price, pid in parts:
                db.add(BillingLine(work_order_id=wo.id, line_type="part", description=label, quantity=qty, unit_price_cents=price, part_item_id=pid))
            db.commit()
            doc, _ = create_order_document(db, wo.id, document_type="invoice", tax_rate="20")
            doc.created_at = doc.frozen_at = now - timedelta(days=days); db.commit()
        # numéros et dates dans le même ordre, comme dans la vraie vie
        for i, d in enumerate(db.scalars(select(BillingDocument).where(BillingDocument.document_type == "invoice").order_by(BillingDocument.id)).all()):
            d.created_at = d.frozen_at = now - timedelta(days=21 - 3 * i)
        db.commit()
        return {"oil_order": scratched.id, "photo_order": scratched.id}


def set_photo_time(order: int) -> None:
    """Les photos sont envoyées en vrai par le compte du mécanicien ; seule l'heure est placée le matin, à l'arrivée du véhicule."""
    import sqlite3
    db = next(Path(os.environ["GARAGE_ERP_DATA_DIR"]).rglob("*.db"), None) or next(Path(os.environ["GARAGE_ERP_DATA_DIR"]).rglob("*.sqlite*"))
    con = sqlite3.connect(db)
    for i, (pid,) in enumerate(con.execute("select id from vehicle_photos where work_order_id=? order by id", (order,)).fetchall()):
        day = datetime.now().strftime("%Y-%m-%d")
        con.execute("update vehicle_photos set taken_at=? where id=?", (f"{day} 07:1{2 + i // 2}:00.000000", pid))
    con.commit(); con.close()


HIDE = (".doxis-assistant-launcher,[class*=copilot],.assistant-fab,.sidebar-footer{display:none!important}"
        "*{caret-color:transparent!important;scroll-behavior:auto!important}")


def shoot(password: str, out: Path, cars: Path, info: dict) -> None:
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--lang=fr-FR"], env={**os.environ, "LANG": "fr_FR.UTF-8", "LANGUAGE": "fr", "LC_ALL": "fr_FR.UTF-8"})
        def session(user, dsf=3):
            c = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=dsf, is_mobile=True, has_touch=True, locale="fr-FR",
                              timezone_id="Europe/Paris", accept_downloads=True)
            pg = c.new_page(); pg.goto(BASE + "/login"); pg.fill("input[name=username]", user); pg.fill("input[name=password]", password)
            pg.press("input[name=password]", "Enter"); pg.wait_for_load_state("networkidle"); assert "/login" not in pg.url, user
            return pg
        def go(pg, path):
            pg.goto(BASE + path); pg.add_style_tag(content=HIDE); pg.wait_for_load_state("networkidle"); pg.wait_for_timeout(300)
        rects = {}
        def snap(pg, sel, name, marks=(), pad=0):
            el = pg.locator(sel).first; el.scroll_into_view_if_needed(); pg.wait_for_timeout(150)
            if pad: el.evaluate("e=>e.scrollIntoView({block:'center'})"); pg.wait_for_timeout(150)
            o = el.bounding_box()
            if pad:                                              # un peu de la page autour : aucun texte collé au bord de la carte
                o = {"x": o["x"] - pad, "y": o["y"] - pad, "width": o["width"] + 2 * pad, "height": o["height"] + 2 * pad}
                pg.screenshot(path=str(out / f"{name}.png"), clip=o)
            else: el.screenshot(path=str(out / f"{name}.png")); o = el.bounding_box()   # la capture fait défiler la page
            for key, s in marks:
                q = pg.locator(s).first.bounding_box()
                k = pg.evaluate('devicePixelRatio')
                rects[f"{name}:{key}"] = [round(k * v) for v in (q["x"] - o["x"], q["y"] - o["y"], q["x"] - o["x"] + q["width"], q["y"] - o["y"] + q["height"])]
        # 1. photos d'arrivée, sur le téléphone du mécanicien
        m = session("julien"); go(m, f"/mecano/{info['photo_order']}")
        views = ["avant", "profil_gauche", "profil_droit", "arriere"]
        snap(m, "[data-photo-panel]", "ph0", [(v, f"[data-photo-tile]:has([data-view={v}])") for v in views])
        for i, v in enumerate(views, 1):
            m.set_input_files(f"[data-photo-input][data-view={v}]", str(cars / f"{v}.jpg"))
            m.wait_for_function("n=>document.querySelectorAll('.photo-tile.has-photo').length==n", arg=i); m.wait_for_timeout(700)
            snap(m, "[data-photo-panel]", f"ph{i}")
        set_photo_time(info["photo_order"])
        g = session("direction"); go(g, f"/photos?ordre={info['photo_order']}")
        g2 = session("direction", 6); go(g2, f"/photos?ordre={info['photo_order']}"); snap(g2, ".photo-card:has(img[alt='Profil gauche'])", "ph-carte", [("nom", ".photo-card:has(img[alt='Profil gauche']) span")], pad=8)
        # 2. prix de vente sous le prix d'achat, puis « Vendue à perte » dans le pilotage
        go(g, "/inventory"); f = "form[action='/inventory/parts'] "
        g.fill(f + "input[name=label]", "Disque de frein avant")
        g.evaluate("s=>document.querySelector(s).setAttribute('data-cap','1')", "form[action='/inventory/parts'] .field-row:has(input[name=unit_cost])")
        def price(n):
            r = g.evaluate("""()=>{const a=document.querySelector("form[action='/inventory/parts'] .field-row:has(input[name=unit_cost])").getBoundingClientRect();
                const w=document.querySelector("form[action='/inventory/parts'] [data-price-warning]");const h=w.hidden?0:w.getBoundingClientRect().bottom;
                return [a.left,a.top+scrollY,a.right,Math.max(a.bottom+scrollY,h?h+scrollY:0)]}""")
            g.screenshot(path=str(out / f"{n}.png"), full_page=True, clip={"x": 0, "y": r[1] - 14, "width": 390, "height": 330}); rects[n] = r
        g.fill(f + "input[name=unit_cost]", ""); g.fill(f + "input[name=sale_price]", ""); price("px0")
        for i, t in enumerate(["6", "62"], 1): g.fill(f + "input[name=unit_cost]", t); price(f"px{i}")
        for i, t in enumerate(["4", "49"], 3): g.fill(f + "input[name=sale_price]", t); price(f"px{i}")
        go(g, "/analytics"); snap(g, "#marges-pieces", "perte", [("ligne", "#marges-pieces tbody tr"), ("constat", "#marges-pieces tbody td"), ("achat", "#marges-pieces tbody td:nth-child(5)"), ("vente", "#marges-pieces tbody td:nth-child(4)")])
        # 3. huile : fût avant, saisie sur l'OR, fût après, ligne de facture
        go(g, "/inventory"); snap(g, ".fluid-card", "fut-avant", [("chiffres", ".fluid-card .fluid-numbers"), ("jauge", ".fluid-card .fluid-gauge")])
        go(g, f"/work-orders/{info['oil_order']}")
        g.evaluate("document.querySelectorAll('details').forEach(d=>{if(d.querySelector('#oil')||d.id=='oil')d.open=true})"); g.wait_for_timeout(400)
        g.screenshot(path=str(out / "or-avant.png"), full_page=True)
        o = "#oil form.oil-form "; g.fill(o + "input[name=liters]", ""); snap(g, "#oil form.oil-form", "huile0", [("bouton", o + "button"), ("litres", o + "input[name=liters]")], pad=24)
        for i, t in enumerate(["4", "4,", "4,3"], 1): g.fill(o + "input[name=liters]", t); snap(g, "#oil form.oil-form", f"huile{i}", pad=24)
        g.click(o + "button"); g.wait_for_load_state("networkidle"); g.add_style_tag(content=HIDE)
        g.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)"); g.wait_for_timeout(400)
        g.screenshot(path=str(out / "or-apres.png"), full_page=True); (out / "or-apres.html").write_text(g.content())
        g.evaluate("document.querySelectorAll('.guided-billing-lines>div').forEach(e=>{if(e.innerText.includes('Huile moteur'))e.dataset.cap='huile'})")
        snap(g, ".billing-lines-panel", "facture-huile", [("ligne", "[data-cap=huile]")])
        go(g, "/inventory"); snap(g, ".fluid-card", "fut-apres", [("chiffres", ".fluid-card .fluid-numbers"), ("jauge", ".fluid-card .fluid-gauge")])
        # 4. journal des ventes : période, totaux, tableur vraiment téléchargé
        go(g, "/billing/journal"); snap(g, "[data-sales-journal-period]", "jr-periode", pad=14)
        now = datetime.now(); first = now.replace(day=1).strftime("%Y-%m-%d"); last = (now.replace(day=28) + timedelta(days=4)); last = (last - timedelta(days=last.day)).strftime("%Y-%m-%d")
        g.fill("input[name=debut]", first); g.fill("input[name=fin]", last); g.evaluate("document.activeElement.blur()"); snap(g, "[data-sales-journal-period]", "jr-periode2", [("bouton", "[data-sales-journal-period] button")], pad=14)
        go(g, f"/billing/journal?debut={first}&fin={last}"); snap(g, "[data-sales-journal-rows]", "jr-lignes", [(f"l{i}", f"[data-sales-journal-rows] tbody tr:nth-child({i})") for i in range(1, 8)])
        snap(g, "p:has(> [data-sales-journal-download])", "jr-bouton", [("bouton", "[data-sales-journal-download]")], pad=16)
        g.set_viewport_size({"width": 640, "height": 900}); g.wait_for_timeout(300); snap(g, "[data-sales-journal-total]", "jr-totaux", pad=14)
        with g.expect_download() as d: g.click("[data-sales-journal-download]")
        d.value.save_as(str(out / "journal.csv")); (out / "journal-nom.txt").write_text(d.value.suggested_filename)
        (out / "rects.json").write_text(json.dumps(rects, indent=1)); b.close()


def main() -> int:
    if sys.argv[-1] == "--seed-only":
        print(json.dumps(seed(os.environ["CAPTURES_PASSWORD"]))); return 0
    out, cars = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(); out.mkdir(parents=True, exist_ok=True)
    data = tempfile.mkdtemp(prefix="sidokis-serie-"); password = "Essai-" + secrets.token_urlsafe(12)
    os.environ["GARAGE_ERP_DATA_DIR"] = data; os.environ["TZ"] = "Europe/Paris"; time.tzset(); os.environ.pop("DOXIS_CLOUD_INSTANCE", None)
    env = {**os.environ, "PYTHONPATH": str(ROOT), "PYTHONDONTWRITEBYTECODE": "1", "DOXIS_VEHICLE_DATA_OFFLINE": "1"}
    srv = None
    try:
        r = subprocess.run([sys.executable, __file__, "--seed-only"], cwd=data, env={**env, "CAPTURES_PASSWORD": password}, capture_output=True, text=True)
        if r.returncode: print(r.stderr[-3000:]); return 1
        info = json.loads(r.stdout.strip().splitlines()[-1]); print(info)
        srv = subprocess.Popen([sys.executable, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", str(PORT)], cwd=ROOT, env=env,
                               stdout=subprocess.DEVNULL, stderr=open(out / "serveur.log", "w"))
        for _ in range(60):
            try: urllib.request.urlopen(BASE + "/api/health", timeout=2); break
            except Exception: time.sleep(1)
        shoot(password, out, cars, info); print("ok"); return 0
    finally:
        if srv:
            srv.terminate()
            try: srv.wait(timeout=15)
            except subprocess.TimeoutExpired: srv.kill()
        shutil.rmtree(data, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
