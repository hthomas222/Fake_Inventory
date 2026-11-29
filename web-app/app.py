import os
import psycopg
from psycopg.rows import dict_row
from flask import Flask, render_template, request

app = Flask(__name__)


def secret(file_env_var, direct_env_var, default):
    secret_path = os.getenv(file_env_var)
    if secret_path and os.path.exists(secret_path):
        with open(secret_path, "r", encoding="utf-8") as f:
            return f.read().strip()
    return os.getenv(direct_env_var, default)


def get_connection():
    db_host = os.getenv("DB_HOST", "localhost")
    db_port = os.getenv("DB_PORT", "5432")
    db_name = os.getenv("DB_NAME", "test_db")
    db_user = secret("DB_USER_FILE", "DB_USER", "postgres")
    db_password = secret("DB_PASSWORD_FILE", "DB_PASSWORD", "password")

    conninfo = (
        f"dbname={db_name} user={db_user} password={db_password} "
        f"host={db_host} port={db_port}"
    )
    return psycopg.connect(conninfo, row_factory=dict_row)


@app.route("/", methods=["GET", "POST"])
def index():
    items = []
    error = None
    selected_category = ""

    if request.method == "POST":
        selected_category = request.form.get("category", "").strip()

    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                if selected_category:
                    cur.execute(
                        """
                        SELECT id, sku, name, category, quantity, price
                        FROM inventory
                        WHERE category = %s
                        ORDER BY id ASC;
                        """,
                        (selected_category,),
                    )
                else:
                    cur.execute(
                        """
                        SELECT id, sku, name, category, quantity, price
                        FROM inventory
                        ORDER BY id ASC;
                        """
                    )
                items = cur.fetchall()
    except psycopg.Error as exc:
        error = str(exc)

    return render_template(
        "index.html",
        items=items,
        error=error,
        selected_category=selected_category,
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)