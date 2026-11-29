# Fake Inventory Database

A local PostgreSQL database setup that seeds 100 fake inventory items using Python (`psycopg`) and Docker Compose, reads database credentials from secret files, and automates startup, seeding, and image cleanup through a `Makefile` without requiring a `Dockerfile`.

## Project Structure

```text
.
├── Makefile
├── README.md
├── postgres_database/
│   ├── database_population.py
│   └── docker-compose.yml
└── secrets/
    ├── db_password.txt
    └── db_user.txt
```

## Prerequisites

* Docker and Docker Compose
* make
* python

## Setup

### 1. Create Secret Files

Create a `secrets/` folder at the project root with separate files for the username and password (avoid trailing spaces or extra blank lines):

* `secrets/db_user.txt` — e.g. `postgres`
* `secrets/db_password.txt` — e.g. `password`

Add `secrets/` to `.gitignore` so credentials stay out of version control.


## Usage

Run commands from the project root directory:

* **Validate Compose config:**
  ```bash
  docker compose -f postgres_database/docker-compose.yml config
  ```
* **Start database, seed 100 items, remove seed container (`--rm`), and delete `python:3.12-slim`:**
  ```bash
  make build
  ```
  (`make up-and-clean` runs the same sequence.)
* **Stop containers and network (keeps `postgres_data` volume):**
  ```bash
  make down
  ```

## Database Schema

`database_population.py` creates `inventory` if it does not exist and inserts 100 items (`INV-0001` through `INV-0100`) using `ON CONFLICT (sku) DO NOTHING` so repeated runs do not duplicate rows:

| Column | Type | Constraints |
| :--- | :--- | :--- |
| `id` | `SERIAL` | `PRIMARY KEY` |
| `sku` | `VARCHAR(20)` | `UNIQUE NOT NULL` |
| `name` | `VARCHAR(100)` | `NOT NULL` |
| `category` | `VARCHAR(50)` | `NOT NULL` |
| `quantity` | `INTEGER` | `NOT NULL CHECK (quantity >= 0)` |
| `price` | `NUMERIC(10, 2)` | `NOT NULL CHECK (price >= 0)` |