from flask import Blueprint, render_template, g
from auth import login_required, admin_required
order_bp = Blueprint("order", __name__, url_prefix="/order")  # prefix for all routes in this blueprint

# Example:
# @order_bp.route("/orders")
# @login_required
# def orders():
#     return render_template("orders.html", usuario=g.usuario)
