"""Captures « Travail terminé, argent pas encaissé ? » (page « À facturer ») sur le garage FICTIF (base jetable, serveur 127.0.0.1)."""
from __future__ import annotations
import json, os, re, secrets, subprocess, sys, tempfile, time, urllib.request
from html import unescape
from pathlib import Path
from urllib.parse import unquote

ROOT = Path("/home/claude/doxis")
PORT = 8767
PHONE = {"width": 390, "height": 844}


def seed(password: str) -> dict:
    sys.path.insert(0, str(ROOT))
    from sqlalchemy import select
    from app.db import SessionLocal, init_db
    from app.models import BillingLine, User, WorkOrder
    from app.services import demo_garage, demo_libre, workshop_flow
    from app.services.security import hash_password
    from app.services.settings import set_settings
    init_db()
    with SessionLocal() as db:
        set_settings(db, {**demo_libre.FICTIONAL_IDENTITY, "company.trade_name": "Garage du Centre",
                          "company.legal_name": "Garage du Centre (fictif)"})
        db.commit()
        demo_garage.load_demo(db)
        db.commit()
        sys.path.insert(0, str(ROOT / "tools"))
        import capture_vitrine
        capture_vitrine.neutralise_demo_marks(db)
        from app.models import Vehicle
        for index, vehicle in enumerate(db.scalars(select(Vehicle).order_by(Vehicle.id)).all()):
            vehicle.registration = capture_vitrine.PLATES[index % len(capture_vitrine.PLATES)]
            vehicle.vin = f"VF1R{index:02d}A0{index + 3}H{652180 + index * 7}"[:17]
            if vehicle.status == "demo":
                vehicle.status = "provisional"
        db.commit()
        orders = db.scalars(select(WorkOrder).where(WorkOrder.status.in_(workshop_flow.OPEN_STATUSES)).order_by(WorkOrder.id)).all()
        orders = [o for o in orders if o.client and o.vehicle]
        lots = [[("part", "Disques et plaquettes avant", 1, 15390), ("labor", "Remplacement disques et plaquettes avant", 1.2, 6500)],
                [("part", "Kit de distribution", 1, 18900), ("labor", "Remplacement distribution", 4, 6500)],
                [("part", "Batterie", 1, 12900), ("labor", "Remplacement batterie", 0.5, 6500)]]
        info = []
        for o, lines in zip(orders, lots):
            for line in db.scalars(select(BillingLine).where(BillingLine.work_order_id == o.id)).all():
                db.delete(line)
            for kind, label, qty, price in lines:
                db.add(BillingLine(work_order_id=o.id, line_type=kind, description=label, quantity=qty, unit_price_cents=price))
            db.flush()
            info.append({"id": o.id, "lines": [l.id for l in db.scalars(select(BillingLine).where(BillingLine.work_order_id == o.id)).all()]})
        db.add(User(username="direction.capture", display_name="Direction", role="owner", password_hash=hash_password(password)))
        db.commit()
        return {"orders": info}


def finish(ids: list[int]) -> None:
    """Devis acceptés par le client (réponse fictive), étapes « Fait », OR terminés : l'état réel d'avant « Facturer »."""
    sys.path.insert(0, str(ROOT))
    from datetime import datetime
    from sqlalchemy import select
    from app.db import SessionLocal
    from app.models import BillingDocument, QuoteResponse, WorkOrder, WorkOrderStep
    with SessionLocal() as db:
        for order_id in ids:
            order = db.get(WorkOrder, order_id)
            for quote in db.scalars(select(BillingDocument).where(BillingDocument.work_order_id == order_id, BillingDocument.document_type == "quote")).all():
                db.add(QuoteResponse(document_id=quote.id, client_id=order.client_id, decision="accepted"))
            for step in db.scalars(select(WorkOrderStep).where(WorkOrderStep.work_order_id == order_id)).all():
                step.state = "done"
            order.status = "done"; order.ready_at = datetime.now()
        db.commit()


def main() -> int:
    out = Path(sys.argv[1]).resolve()
    if len(sys.argv) > 2 and sys.argv[2] == "--seed-only":
        print(json.dumps(seed(os.environ["CAPTURES_PASSWORD"]), ensure_ascii=False))
        return 0
    if len(sys.argv) > 2 and sys.argv[2] == "--finish":
        finish([int(i) for i in sys.argv[3:]])
        return 0
    out.mkdir(parents=True, exist_ok=True)
    data_dir = Path(tempfile.mkdtemp(prefix="doxis-cap-afact-"))
    password = "Essai-" + secrets.token_urlsafe(12)
    env = {**os.environ, "GARAGE_ERP_DATA_DIR": str(data_dir), "CAPTURES_PASSWORD": password, "PYTHONPATH": str(ROOT),
           "DOXIS_VEHICLE_DATA_OFFLINE": "1"}
    env.pop("DOXIS_CLOUD_INSTANCE", None)
    r = subprocess.run([sys.executable, __file__, str(out), "--seed-only"], cwd=ROOT, env=env, capture_output=True, text=True)
    if r.returncode:
        print(r.stderr[-3000:]); return 1
    info = json.loads(r.stdout.strip().splitlines()[-1]); print(info)
    env.pop("CAPTURES_PASSWORD")
    server = subprocess.Popen([sys.executable, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", str(PORT)],
                              cwd=ROOT, env=env, stdout=subprocess.DEVNULL, stderr=open(out / "server.log", "w"))
    base = f"http://127.0.0.1:{PORT}"
    try:
        for _ in range(60):
            try:
                urllib.request.urlopen(base + "/api/health", timeout=2); break
            except Exception:
                time.sleep(1)
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            browser = p.chromium.launch()
            g = browser.new_context(viewport=PHONE, device_scale_factor=3, is_mobile=True, has_touch=True, locale="fr-FR")
            page = g.new_page()
            page.goto(base + "/login")
            page.fill("input[name=username]", "direction.capture")
            page.fill("input[name=password]", password)
            page.press("input[name=password]", "Enter")
            page.wait_for_load_state("networkidle")
            CSS = ".copilot-fab,#copilot-fab,.assistant-fab,[class*=copilot]{display:none!important}"
            import urllib.parse
            for o in info["orders"]:
                r = page.request.post(f"{base}/work-orders/{o['id']}/devis", data=urllib.parse.urlencode([("on", f"line:{i}") for i in o["lines"]]),
                                      headers={"origin": base, "content-type": "application/x-www-form-urlencoded"})
                print("devis", r.status, r.url)
            subprocess.run([sys.executable, __file__, str(out), "--finish", *[str(o["id"]) for o in info["orders"]]], cwd=ROOT, env=env, check=True)
            page.goto(base + "/billing/a-facturer"); page.add_style_tag(content=CSS); page.wait_for_timeout(500)
            page.evaluate("[...document.querySelectorAll('a,button,div')].filter(e=>getComputedStyle(e).position==='fixed'&&/IA/.test(e.textContent)&&e.offsetWidth<120).forEach(e=>e.remove())")
            page.screenshot(path=str(out / "p1-a-facturer.png"), full_page=True)
            page.locator("table.premium-table").screenshot(path=str(out / "p1-table.png"))
            page.locator("[data-to-invoice-row]").nth(1).get_by_role("button", name="Facturer").click()
            page.wait_for_load_state("networkidle"); page.add_style_tag(content=CSS); page.wait_for_timeout(600)
            print("après Facturer", page.url)
            page.screenshot(path=str(out / "p2-apres.png"), full_page=True)
            browser.close()
        return 0
    finally:
        server.terminate()
        try:
            server.wait(timeout=15)
        except subprocess.TimeoutExpired:
            server.kill()


if __name__ == "__main__":
    sys.exit(main())
