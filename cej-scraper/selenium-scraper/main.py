import os, time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup

BASE_URL = os.getenv("BASE_URL", "https://cej.pj.gob.pe")
USER_AGENT = os.getenv("USER_AGENT", "MiScraper/1.0")

def crear_driver(headless=True):
    chrome_options = Options()
    if headless:
        chrome_options.add_argument("--headless=new")
    chrome_options.add_argument(f"user-agent={USER_AGENT}")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    driver = webdriver.Chrome(ChromeDriverManager().install(), options=chrome_options)
    driver.set_page_load_timeout(30)
    return driver

def buscar_expediente(codigo, parte):
    driver = crear_driver(headless=True)
    try:
        driver.get(f"{BASE_URL}/")
        time.sleep(2)
        html = driver.page_source
        soup = BeautifulSoup(html, "lxml")
        fila = soup.select_one(".resultados tr")
        if not fila:
            return None
        cols = [td.get_text(strip=True) for td in fila.select("td")]
        return cols
    finally:
        driver.quit()

if __name__ == "__main__":
    print(buscar_expediente("000123-2024-0-LL-PE", "GARCIA"))
