"""Captures « le client accepte le devis sur son téléphone » sur le garage FICTIF (base jetable, serveur 127.0.0.1)."""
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
    from app.services import demo_garage, workshop_flow
    from app.services.security import hash_password
    from app.services.settings import set_settings
    init_db()
    with SessionLocal() as db:
        set_settings(db, {"company.trade_name": "Garage du Centre", "company.legal_name": "Garage du Centre (fictif)",
                          "company.country": "France", "company.phone": "01 00 00 00 00", "billing.currency": "EUR"})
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
        best = next(o for o in orders if o.client and o.client.phone)
        for line in db.scalars(select(BillingLine).where(BillingLine.work_order_id == best.id)).all():
            db.delete(line)
        db.add(BillingLine(work_order_id=best.id, line_type="part", description="Plaquettes de frein avant", quantity=1,
                           unit_price_cents=6490))
        db.add(BillingLine(work_order_id=best.id, line_type="part", description="Disques de frein avant (la paire)", quantity=1,
                           unit_price_cents=8900))
        db.add(BillingLine(work_order_id=best.id, line_type="labor", description="Remplacement disques et plaquettes avant",
                           quantity=1.2, unit_price_cents=6500))
        db.add(User(username="direction.capture", display_name="Direction", role="owner", password_hash=hash_password(password)))
        db.commit()
        return {"order": best.id, "client": best.client.display_name, "plate": best.vehicle.registration}


def main() -> int:
    out = Path(sys.argv[1]).resolve()
    if len(sys.argv) > 2 and sys.argv[2] == "--seed-only":
        print(json.dumps(seed(os.environ["CAPTURES_PASSWORD"]), ensure_ascii=False))
        return 0
    out.mkdir(parents=True, exist_ok=True)
    data_dir = Path(tempfile.mkdtemp(prefix="doxis-cap-devis-"))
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
            g = browser.new_context(viewport={"width": 1280, "height": 900}, device_scale_factor=2, locale="fr-FR")
            page = g.new_page()
            page.goto(base + "/login")
            page.fill("input[name=username]", "direction.capture")
            page.fill("input[name=password]", password)
            page.press("input[name=password]", "Enter")
            page.wait_for_load_state("networkidle")
            HIDE = "document.querySelectorAll('.protection-banner, .backup-banner, [data-protection-notice]').forEach(e=>e.remove());"
            page.goto(f"{base}/work-orders/{info['order']}/devis")
            page.add_style_tag(content=".copilot-fab,#copilot-fab,.assistant-fab{display:none!important}")
            for key in ("need:3", "need:4"):
                box = page.locator(f'[data-quote-row="{key}"] input[type=checkbox]')
                if box.count():
                    box.first.uncheck()
            page.wait_for_timeout(500)
            page.screenshot(path=str(out / "g1-devis-ecran.png"), full_page=True)
            gp = browser.new_context(viewport={"width": 430, "height": 932}, device_scale_factor=3, is_mobile=True, has_touch=True, locale="fr-FR")
            pp = gp.new_page()
            pp.goto(base + "/login")
            pp.fill("input[name=username]", "direction.capture")
            pp.fill("input[name=password]", password)
            pp.press("input[name=password]", "Enter")
            pp.wait_for_load_state("networkidle")
            pp.goto(f"{base}/work-orders/{info['order']}/devis")
            pp.add_style_tag(content=".copilot-fab,#copilot-fab,.assistant-fab,[class*=copilot]{display:none!important}")
            for key in ("need:3", "need:4"):
                box = pp.locator(f'[data-quote-row="{key}"] input[type=checkbox]')
                if box.count():
                    box.first.uncheck()
            pp.evaluate("window.scrollTo(0,0)")
            pp.wait_for_timeout(500)
            pp.screenshot(path=str(out / "g1p-devis-tel.png"), full_page=True)
            gp.close()
            # tous les choix : on renvoie la liste complète
            import urllib.parse
            body = urllib.parse.urlencode([("on", "line:15"), ("on", "line:16"), ("on", "line:17")])
            resp = page.request.post(f"{base}/work-orders/{info['order']}/devis", data=body,
                                     headers={"origin": base, "content-type": "application/x-www-form-urlencoded"})
            print("post2", resp.status, resp.url)
            m = re.search(r"/billing/(\d+)", resp.url)
            qid = m.group(1) if m else None
            page.goto(f"{base}/billing/{qid}")
            html = page.content()
            (out / "g2.html").write_text(html)
            link = re.search(r'data-channel="whatsapp" href="([^"]+)"', html)
            text = unquote(unescape(link.group(1)))
            (out / "whatsapp.txt").write_text(text)
            frag = re.search(r"/app#(code=[A-Z0-9-]+&devis=\d+)", text).group(1)
            page.screenshot(path=str(out / "g2-devis-envoye.png"), full_page=True)
            c = browser.new_context(viewport=PHONE, device_scale_factor=3, is_mobile=True, has_touch=True, locale="fr-FR")
            ph = c.new_page()
            ph.goto(f"{base}/app#{frag}")
            ph.wait_for_timeout(1000)
            ph.screenshot(path=str(out / "c0-activer.png"))
            ph.click("button.cta")
            ph.wait_for_timeout(1500)
            ph.screenshot(path=str(out / "c1-devis.png"))
            (out / "c1.html").write_text(ph.content())
            acc = ph.locator('button[data-ans="accepted"]')
            print("accepter visibles", acc.count())
            if acc.count() == 0:
                ph.locator("[data-q], .quote, .card").first.click()
                ph.wait_for_timeout(800)
                ph.screenshot(path=str(out / "c1b-detail.png"))
            acc = ph.locator('button[data-ans="accepted"]').first
            acc.scroll_into_view_if_needed()
            ph.wait_for_timeout(300)
            ph.screenshot(path=str(out / "c2-accepter.png"))
            acc.click()
            ph.wait_for_timeout(600)
            ph.screenshot(path=str(out / "c3-confirmer.png"))
            ph.get_by_text("Oui, j’accepte").click()
            ph.wait_for_timeout(1200)
            ph.screenshot(path=str(out / "c4-accepte.png"))
            page.goto(f"{base}/billing/{qid}")
            page.wait_for_timeout(600)
            page.screenshot(path=str(out / "g3-devis-accepte.png"), full_page=True)
            page.goto(f"{base}/work-orders/{info['order']}")
            page.wait_for_timeout(600)
            page.screenshot(path=str(out / "g4-or.png"), full_page=True)
            print("ok", qid)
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
