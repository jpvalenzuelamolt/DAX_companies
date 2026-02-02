import duckdb
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "data", "dax.duckdb")

con = duckdb.connect(DB_PATH)

con.execute("""
CREATE OR REPLACE TABLE cap_sec AS
SELECT
    d.sector,
    SUM(f.market_cap) AS total_market_cap
FROM dax d
JOIN finance f
    ON d.ticker = f.ticker
GROUP BY d.sector
ORDER BY total_market_cap DESC
""")

print(con.execute("SELECT * FROM cap_sec").fetchdf())

con.close()
print('TABLE cap_sec CREATED !!!')
