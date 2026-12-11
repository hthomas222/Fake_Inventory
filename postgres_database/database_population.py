import os
import random
import psycopg


def read_secret_or_env(file_env_var, direct_env_var, default):
    secret_path = os.getenv(file_env_var)
    if secret_path and os.path.exists(secret_path):
        with open(secret_path, "r", encoding="utf-8") as f:
            return f.read().strip()
    return os.getenv(direct_env_var, default)


db_host = os.getenv("DB_HOST", "localhost")
db_port = os.getenv("DB_PORT", "5432")
db_name = os.getenv("DB_NAME", "test_db")
db_user = read_secret_or_env("DB_USER_FILE", "DB_USER", "postgres")
db_password = read_secret_or_env("DB_PASSWORD_FILE", "DB_PASSWORD", "password")

connection_string = (
    f"dbname={db_name} user={db_user} password={db_password} "
    f"host={db_host} port={db_port}"
)

categories = ["Electronics", "Office Supplies", "Furniture", "Tools", "Packaging"]
adjectives = ["Pro", "Compact", "Heavy-Duty", "Wireless", "Standard", "Eco"]
nouns = ["Widget", "Scanner", "Keyboard", "Chair", "Drill", "Box", "Monitor", "Lamp"]

items = []
for i in range(1, 101):
    sku = f"INV-{i:04d}"
    name = f"{random.choice(adjectives)} {random.choice(nouns)} #{i}"
    category = random.choice(categories)
    quantity = random.randint(0, 250)
    price = round(random.uniform(4.99, 499.99), 2)
    items.append((sku, name, category, quantity, price))

create_table_sql = """
CREATE TABLE IF NOT EXISTS inventory (
    id SERIAL PRIMARY KEY,
    sku VARCHAR(20) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    category VARCHAR(50) NOT NULL,
    quantity INTEGER NOT NULL CHECK (quantity >= 0),
    price NUMERIC(10, 2) NOT NULL CHECK (price >= 0)
);
"""

insert_sql = """
INSERT INTO inventory (sku, name, category, quantity, price)
VALUES (%s, %s, %s, %s, %s)
ON CONFLICT (sku) DO NOTHING;
"""

with psycopg.connect(connection_string) as conn:
    with conn.cursor() as cur:
        cur.execute(create_table_sql)
        cur.executemany(insert_sql, items)

        cur.execute("SELECT COUNT(*) FROM inventory;")
        total_rows = cur.fetchone()[0]
        print(f"Total rows in inventory: {total_rows}")

        cur.execute(
            "SELECT id, sku, name, category, quantity, price FROM inventory ORDER BY id LIMIT 10;"
        )
        for row in cur.fetchall():
            print(row)
