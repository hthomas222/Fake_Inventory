# How to Run and Expected Output

Run all commands from your project root folder.

## 1. Start Database, Seed Data, and Clean Up (`make build`)

Starts the PostgreSQL `db` container, runs `seed_inventory` with `--rm` so the temporary seed container deletes itself on exit, and removes the `python:3.12-slim` image.

```bash
make build
```

**Expected output:**

* Docker Compose creates the network and volume and starts `postgres` until its health check passes.
* `seed_inventory` installs `psycopg[binary]`, populates the `inventory` table, and prints the row count and first 10 rows:

```text
Total rows in inventory: 100
(1, 'INV-0001', 'Pro Widget #1', 'Electronics', 142, Decimal('89.50'))
...
```

* `seed_inventory` exits and is removed automatically (`--rm`).
* `docker image rm python:3.12-slim` removes the `python:3.12-slim` image (unless another container still references it).

## 2. Start the Flask Web App (`python3 app.py`)

Runs the Flask server on port `5000` so you can view and filter the seeded database rows.

```bash
python3 app.py
```

**Expected output:**

```text
 * Serving Flask app 'app'
 * Debug mode: off
 * Running on all addresses (0.0.0.0)
 * Running on [http://127.0.0.1:5000](http://127.0.0.1:5000)
 * Running on http://<your-local-ip>:5000
Press CTRL+C to quit
```

## 3. View and Filter Data in the Browser

Open `http://localhost:5000` (or `http://127.0.0.1:5000`) in your browser.

**Expected output:**

* A card titled **FAKE INVENTORY — DATA** with the **DATA** tab active.
* A category dropdown and **Load / Filter Data** button.
* Inside the dark terminal box under **The data in the DB is:**, a header line followed by rows from PostgreSQL:

```text
ID   | SKU        | NAME                         | CATEGORY         | QTY   | PRICE
------------------------------------------------------------------------------------
1    | INV-0001   | Pro Widget #1                | Electronics      | 142   | $89.50
...
```

* Selecting a category and clicking **Load / Filter Data** updates the displayed rows to match that category.

## 4. Stop the Database Stack (`make down`)

Stops and removes the `postgres` container and network while keeping the `postgres_data` volume.

```bash
make down
```

**Expected output:**

```text
[+] Running 2/2
 ✔ Container postgres                 Removed
 ✔ Network postgres_database_default  Removed
```