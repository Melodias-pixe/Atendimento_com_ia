from flask import Blueprint, render_template, g
from auth import admin_required

admin_bp = Blueprint("admin", __name__)


@admin_bp.route("/admin")     
@admin_required              
def admin():
    return render_template("admin.html", usuario=g.usuario)
