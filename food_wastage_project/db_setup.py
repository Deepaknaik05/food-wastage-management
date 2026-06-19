"""
db_setup.py
Run this SECOND after generate_data.py.
Creates SQLite database (no MySQL install needed) and loads all 4 CSVs.
Usage: python db_setup.py
"""

import sqlite3
import pandas as pd
import os

DB_PATH = "food_wastage.db"

def create_connection():
    conn = sqlite3.connect(DB_PATH)
    return conn

def create_tables(conn):
    cursor = conn.cursor()

    cursor.executescript("""
        DROP TABLE IF EXISTS claims;
        DROP TABLE IF EXISTS food_listings;
        DROP TABLE IF EXISTS providers;
        DROP TABLE IF EXISTS receivers;

        CREATE TABLE providers (
            Provider_ID   INTEGER PRIMARY KEY,
            Name          TEXT,
            Type          TEXT,
            Address       TEXT,
            City          TEXT,
            Contact       TEXT
        );

        CREATE TABLE receivers (
            Receiver_ID   INTEGER PRIMARY KEY,
            Name          TEXT,
            Type          TEXT,
            City          TEXT,
            Contact       TEXT
        );

        CREATE TABLE food_listings (
            Food_ID       INTEGER PRIMARY KEY,
            Food_Name     TEXT,
            Quantity      INTEGER,
            Expiry_Date   TEXT,
            Provider_ID   INTEGER,
            Provider_Type TEXT,
            Location      TEXT,
            Food_Type     TEXT,
            Meal_Type     TEXT,
            FOREIGN KEY (Provider_ID) REFERENCES providers(Provider_ID)
        );

        CREATE TABLE claims (
            Claim_ID      INTEGER PRIMARY KEY,
            Food_ID       INTEGER,
            Receiver_ID   INTEGER,
            Status        TEXT,
            Timestamp     TEXT,
            FOREIGN KEY (Food_ID)     REFERENCES food_listings(Food_ID),
            FOREIGN KEY (Receiver_ID) REFERENCES receivers(Receiver_ID)
        );
    """)
    conn.commit()
    print("✅ Tables created")

def load_data(conn):
    tables = {
        "providers":     "data/providers_data.csv",
        "receivers":     "data/receivers_data.csv",
        "food_listings": "data/food_listings_data.csv",
        "claims":        "data/claims_data.csv",
    }
    for table, path in tables.items():
        df = pd.read_csv(path)
        df.to_sql(table, conn, if_exists="replace", index=False)
        print(f"✅ Loaded {len(df)} rows → {table}")

    conn.commit()

if __name__ == "__main__":
    if not os.path.exists("data"):
        print("❌ /data folder not found. Run generate_data.py first!")
    else:
        conn = create_connection()
        create_tables(conn)
        load_data(conn)
        conn.close()
        print(f"\n🎉 Database ready → {DB_PATH}")
