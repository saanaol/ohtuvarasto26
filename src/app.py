import math

from flask import (
    Flask,
    abort,
    current_app,
    redirect,
    render_template,
    request,
    url_for,
)

from varasto import Varasto


def _number_from_form(value):
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None

    if not math.isfinite(number):
        return None
    return number


def _warehouses():
    return current_app.config["WAREHOUSES"]


def _render_index(error=None, status=200):
    return (
        render_template(
            "index.html", warehouses=_warehouses().values(), error=error
        ),
        status,
    )


def index():
    return _render_index()


def create_warehouse():
    name = request.form.get("name", "").strip()
    capacity = _number_from_form(request.form.get("capacity"))
    if not name or capacity is None or capacity <= 0:
        return _render_index(
            error="Enter a name and a positive, finite capacity.", status=400
        )

    warehouses = _warehouses()
    warehouse_id = max(warehouses, default=0) + 1
    warehouses[warehouse_id] = {
        "id": warehouse_id,
        "name": name,
        "inventory": Varasto(capacity),
    }
    return redirect(url_for("index"))


def update_stock(warehouse_id, action):
    warehouse = _warehouses().get(warehouse_id)
    if warehouse is None or action not in ("add", "remove"):
        abort(404)

    amount = _number_from_form(request.form.get("amount"))
    if amount is None or amount < 0:
        return _invalid_stock_response(action)

    return _apply_stock_change(warehouse, action, amount)


def _apply_stock_change(warehouse, action, amount):
    inventory = warehouse["inventory"]
    if action == "add":
        error = _addition_error(amount, inventory)
        if error:
            return _render_index(error=error, status=400)
    _change_stock(inventory, action, amount)
    return redirect(url_for("index"))


def _invalid_stock_response(action):
    message = "Enter a nonnegative, finite amount."
    if action == "add":
        message = "Cannot add items: enter a nonnegative, finite amount."
    return _render_index(error=message, status=400)


def _addition_error(amount, inventory):
    remaining = inventory.paljonko_mahtuu()
    if amount > remaining:
        return (
            f"Cannot add {amount:g} items: only "
            f"{remaining:g} capacity remains."
        )
    return None


def _change_stock(inventory, action, amount):
    if action == "add":
        inventory.lisaa_varastoon(amount)
    else:
        inventory.ota_varastosta(amount)


def create_app():
    application = Flask(__name__)
    application.config["WAREHOUSES"] = {}
    application.add_url_rule("/", view_func=index, methods=["GET"])
    application.add_url_rule(
        "/warehouses", view_func=create_warehouse, methods=["POST"]
    )
    application.add_url_rule(
        "/warehouses/<int:warehouse_id>/<action>",
        view_func=update_stock,
        methods=["POST"],
    )
    return application


app = create_app()


if __name__ == "__main__":
    app.run()
