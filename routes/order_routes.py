"""
order_routes.py - Order routes (empty for now).
Add new routes here and protect them with @login_required (or @admin_required).
"""

from flask import Blueprint, render_template, g

from auth import login_required, admin_required

order_bp = Blueprint("order", __name__)

# Example:
# @order_bp.route("/orders")
# @login_required
# def orders():
#     return render_template("orders.html", usuario=g.usuario)
