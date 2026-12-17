import os
import psycopg
from psycopg.rows import dict_row
from flask import Flask, render_template, request, jsonify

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
                    cur.execute("""
                        SELECT id, sku, name, category, quantity, price
                        FROM inventory
                        ORDER BY id ASC;
                        """)
                items = cur.fetchall()
    except psycopg.Error as exc:
        error = str(exc)

    return render_template(
        "index.html",
        items=items,
        error=error,
        selected_category=selected_category,
    )


from decimal import Decimal, InvalidOperation
from flask import Flask, render_template, request


@app.route("/add", methods=["GET", "POST"])
def add():
    message = None
    error = None
    form_data = {}

    if request.method == "POST":
        form_data = {
            "sku": request.form.get("sku", "").strip(),
            "name": request.form.get("name", "").strip(),
            "category": request.form.get("category", "").strip(),
            "quantity": request.form.get("quantity", "").strip(),
            "price": request.form.get("price", "").strip(),
        }

        try:
            qty = int(form_data["quantity"])
            price = Decimal(form_data["price"])

            if (
                not form_data["sku"]
                or not form_data["name"]
                or not form_data["category"]
            ):
                raise ValueError("All fields are required.")
            if qty < 0 or price < 0:
                raise ValueError("Quantity and price must be zero or greater.")

            # Insert into PostgreSQL using parameterized placeholders (%s)
            with get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        INSERT INTO inventory (sku, name, category, quantity, price)
                        VALUES (%s, %s, %s, %s, %s)
                        """,
                        (
                            form_data["sku"],
                            form_data["name"],
                            form_data["category"],
                            qty,
                            price,
                        ),
                    )
                conn.commit()

            message = f"Added '{form_data['name']}' ({form_data['sku']}) to inventory."
            form_data = {}
        except (ValueError, InvalidOperation) as exc:
            error = str(exc)
        except Exception as exc:
            error = str(exc)

    return render_template(
        "add.html", message=message, error=error, form_data=form_data
    )


@app.route("/delete", methods=["GET", "POST"])
def delete():
    message = None
    error = None
    form_data = {}

    if request.method == "POST":
        raw_id = request.form.get("id", "").strip()
        form_data = {"id": raw_id}

        try:
            item_id = int(raw_id)
            if item_id <= 0:
                raise ValueError("ID must be a positive number.")

            with get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        "DELETE FROM inventory WHERE id = %s",
                        (item_id,),
                    )
                    deleted_count = cur.rowcount
                conn.commit()

            if deleted_count == 0:
                error = f"No inventory item found with ID {item_id}."
            else:
                message = f"Deleted item with ID {item_id}."
                form_data = {}
        except ValueError as exc:
            error = str(exc) if str(exc) else "Please enter a valid numeric ID."
        except Exception as exc:
            error = str(exc)

    return render_template(
        "delete.html", message=message, error=error, form_data=form_data
    )

@app.route("/health")
def health_check():
    return jsonify({"status": "healthy"}), 200



if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)  # nosec B104
