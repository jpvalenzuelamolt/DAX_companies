import os
import duckdb
import spacy

#DB_PATH = "data/dax.duckdb"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "data", "dax.duckdb")

nlp = spacy.load("en_core_web_sm")


def extract_entities(text):
    if not text:
        return None

    doc = nlp(text)
    labels = [ent.label_ for ent in doc.ents]

    return ", ".join(labels) if labels else None


def main():
    con = duckdb.connect(DB_PATH)

    finance_data = con.execute("""
        SELECT ticker, about FROM finance
    """).fetchall()

    con.execute("""
        CREATE TABLE IF NOT EXISTS entities (
            ticker TEXT,
            entity_list TEXT
        )
    """)

    con.execute("DELETE FROM entities")

    rows = []
    for ticker, about in finance_data:
        entity_list = extract_entities(about)
        rows.append((ticker, entity_list))

    con.executemany("INSERT INTO entities VALUES (?, ?)", rows)
    con.close()

    print("Entities table created !!! ")


if __name__ == "__main__":
    main()
