import os
import requests
import pandas as pd
import duckdb
from io import StringIO

WIKI_URL = "https://en.wikipedia.org/wiki/DAX"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "data", "dax.duckdb")


def scrape_dax_table():
    headers = {"User-Agent": "Mozilla/5.0"}
    response = requests.get(WIKI_URL, headers=headers)
    response.raise_for_status()

    tables = pd.read_html(StringIO(response.text))

    dax_table = None

    for table in tables:
        # Normalizar columnas (maneja MultiIndex)
        table.columns = (
            table.columns
            .map(lambda x: " ".join(x) if isinstance(x, tuple) else x)
            .astype(str)
            .str.lower()
            .str.strip()
        )

        if "ticker" in table.columns and "company" in table.columns:
            dax_table = table
            break

    if dax_table is None:
        raise RuntimeError("DAX table not found")

    # Buscar columna sector dinámicamente
    sector_col = next(
        (col for col in dax_table.columns if "sector" in col),
        None
    )

    if sector_col is None:
        raise RuntimeError("Sector column not found")

    dax_df = dax_table[["ticker", "company", sector_col]].copy()
    dax_df.columns = ["ticker", "company_name", "sector"]

    # Limpiar strings (forma moderna, sin applymap)
    dax_df = dax_df.map(lambda x: x.strip() if isinstance(x, str) else x)

    return dax_df


def store_dax_table(df):
    # Crear carpeta si no existe
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

    con = duckdb.connect(DB_PATH)

    con.execute("""
        CREATE TABLE IF NOT EXISTS dax (
            ticker TEXT,
            company_name TEXT,
            sector TEXT
        )
    """)

    con.execute("DELETE FROM dax")
    con.register("dax_df", df)
    con.execute("INSERT INTO dax SELECT * FROM dax_df")

    con.close()


if __name__ == "__main__":
    df = scrape_dax_table()
    store_dax_table(df)

    print("DAX table created successfully !!!")
    print(df.head())
