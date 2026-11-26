from . import documentation_bp
from flask import render_template
from ...settings_handling import get_documentation_html

@documentation_bp.route("/")
def index():
    return render_template("documentation.html", documentation_html=get_documentation_html())