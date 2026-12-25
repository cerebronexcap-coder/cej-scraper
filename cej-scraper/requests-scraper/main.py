import os, time, requests
from bs4 import BeautifulSoup
from pathlib import Path

BASE_URL = os.getenv("BASE_URL", "https://cej.pj.gob.pe")
HEADERS = {"User-Agent": os.getenv("USER_AGENT", "MiScraper/1.0")}
DB_PATH = Path(__file__).parent / "expedientes.db"

def init_db():
    import sqlite3
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
    CREATE TABLE IF NOT EXISTS expedientes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        codigo TEXT,
        parte TEXT,
        estado TEXT,
        metadata TEXT,
        fuente TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    """)
    conn.commit()
    conn.close()

def buscar_por_codigo_y_parte(codigo, parte):
    endpoint = f"{BASE_URL}/busqueda"
    params = {"codigo": codigo, "parte": parte}
    with requests.Session() as s:
        s.headers.update(HEADERS)
        r = s.get(endpoint, params=params, timeout=20)
        r.raise_for_status()
        soup = BeautifulSoup(r.text, "lxml")
        fila = soup.select_one("table.resultados tr")
        if not fila:
            return None
        cols = [td.get_text(strip=True) for td in fila.select("td")]
        return cols

def save_expediente(codigo, parte, estado, metadata, fuente):
    import sqlite3
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("INSERT INTO expedientes (codigo, parte, estado, metadata, fuente) VALUES (?, ?, ?, ?, ?)",
              (codigo, parte, str(estado), str(metadata), fuente))
    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_db()
    ejemplos = [("000123-2024-0-LL-PE", "GARCIA")]
    for codigo, parte in ejemplos:
        try:
            meta = buscar_por_codigo_y_parte(codigo, parte)
            if meta:
                save_expediente(codigo, parte, "encontrado", meta, f"{BASE_URL}/busqueda")
                print(f"[OK] {codigo} -> {meta}")
            else:
                save_expediente(codigo, parte, "no_encontrado", {}, f"{BASE_URL}/busqueda")
                print(f"[NO] {codigo} no encontrado")
            time.sleep(1.5)
        except Exception as e:
            print("Error:", e)
            time.sleep(5)
