import os
import duckdb
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from collections import Counter

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "data", "dax.duckdb")
PLOT_DIR = os.path.join(BASE_DIR, "plots")

os.makedirs(PLOT_DIR, exist_ok=True)

con = duckdb.connect(DB_PATH)


# NUMBER 1: Market Cap by Sector
cap_sec = con.execute("SELECT * FROM cap_sec").fetchdf()

plt.figure(figsize=(10, 6))
plt.bar(cap_sec["sector"], cap_sec["total_market_cap"])
plt.xticks(rotation=45, ha="right")
plt.ylabel("Total Market Cap")
plt.title("Total Market Capitalization by Sector")

plt.tight_layout()
plt.savefig(os.path.join(PLOT_DIR, "market_cap_by_sector.png"))
plt.close()


# NUMBER 2: Number of Companies per Sector
companies_per_sector = con.execute("""
    SELECT sector, COUNT(*) AS n_companies
    FROM dax
    GROUP BY sector
    ORDER BY n_companies DESC
    """).fetchdf()

plt.figure(figsize=(10, 6))
plt.bar(companies_per_sector["sector"], companies_per_sector["n_companies"])
plt.xticks(rotation=45, ha="right")
plt.ylabel("Number of Companies")
plt.title("Number of DAX Companies per Sector")
plt.tight_layout()
plt.savefig(os.path.join(PLOT_DIR, "companies_per_sector.png"))
plt.close()


# NUMBER 3: Top 10 Companies by Market Cap
top10 = con.execute("""
    SELECT d.company_name, f.market_cap
    FROM dax d
    JOIN finance f ON d.ticker = f.ticker
    ORDER BY f.market_cap DESC
    LIMIT 10
    """).fetchdf()

plt.figure(figsize=(8, 6))
plt.barh(top10["company_name"], top10["market_cap"])
plt.xlabel("Market Cap")
plt.title("Top 10 DAX Companies by Market Capitalization")
plt.gca().invert_yaxis()
plt.tight_layout()
plt.savefig(os.path.join(PLOT_DIR, "top10_market_cap.png"))
plt.close()


# NUMBER 4: Entity Type Distribution
df_ent = con.execute("SELECT entity_list FROM entities").fetchdf()

all_labels = []
for text in df_ent['entity_list']:
    if text and text != "None":
        # Split "ORG, GPE, PERSON" into separate items
        parts = [x.strip() for x in text.split(',')]
        all_labels.extend(parts)

counts = Counter(all_labels)
df_counts = pd.DataFrame.from_dict(counts, orient='index', columns=['count']).reset_index()
df_counts = df_counts.rename(columns={'index': 'Entity Type'}).sort_values('count', ascending=False)

plt.figure(figsize=(10, 5))
sns.barplot(data=df_counts.head(8), x='count', y='Entity Type', palette='pastel')
plt.title('Most Common Named Entities in Company Descriptions')
plt.xlabel('Frequency')
plt.tight_layout()
plt.savefig(os.path.join(PLOT_DIR, "entity_distribution.png"))

# OPTIONAL: Average Market Cap by Sector
avg_cap = con.execute("""
    SELECT
        d.sector,
        AVG(f.market_cap) AS avg_market_cap
    FROM dax d
    JOIN finance f ON d.ticker = f.ticker
    GROUP BY d.sector
    ORDER BY avg_market_cap DESC
""").fetchdf()

plt.figure(figsize=(10, 6))
plt.bar(avg_cap["sector"], avg_cap["avg_market_cap"])
plt.xticks(rotation=45, ha="right")
plt.ylabel("Average Market Cap")
plt.title("Average Market Capitalization by Sector")
plt.tight_layout()
plt.savefig(os.path.join(PLOT_DIR, "avg_market_cap_by_sector.png"))
plt.close()


con.close()
print("All plots generated in  folder plots")
