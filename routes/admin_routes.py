from flask import Blueprint, render_template, g
from auth import admin_required

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")  # prefix for all routes in this blueprint


@admin_bp.route("/dashboard")     
@admin_required              
def dashboard():
    return render_template("admin.html", usuario=g.usuario)
