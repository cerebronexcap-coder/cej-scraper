import os
from playwright.sync_api import sync_playwright
from pathlib import Path

BASE_URL = os.getenv("BASE_URL", "https://cej.pj.gob.pe")
USER_AGENT = os.getenv("USER_AGENT", "MiScraper/1.0")
DB_PATH = Path(__file__).parent / "playwright_expedientes.db"

def buscar_expediente(codigo, parte, headless=True):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless, args=["--no-sandbox"])
        context = browser.new_context(user_agent=USER_AGENT)
        page = context.new_page()
        page.goto(f"{BASE_URL}/", timeout=30000)
        # Ajusta selectores reales
        try:
            page.fill("#codigo_input", codigo)
            page.fill("#parte_input", parte)
            page.click("#buscar_btn")
            page.wait_for_selector(".resultados", timeout=15000)
        except Exception:
            browser.close()
            return None
        rows = page.query_selector_all(".resultados tr")
        resultados = []
        for r in rows:
            cols = [c.inner_text().strip() for c in r.query_selector_all("td")]
            resultados.append(cols)
        browser.close()
    print(resultados)
    return resultados

if __name__ == "__main__":
    print(buscar_expediente("000123-2024-0-LL-PE", "GARCIA", headless=True))
