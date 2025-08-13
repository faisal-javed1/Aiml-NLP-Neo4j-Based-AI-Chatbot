from flask import Blueprint, render_template,redirect,url_for
from flask_login import login_required,current_user
views = Blueprint("views", __name__)

# Default route to serve the chat interface
@views.route("/")
def home():
    return render_template("home.html")  # Renders from "website/template/home.html"
