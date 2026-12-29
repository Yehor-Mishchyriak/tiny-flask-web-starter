# external
from flask import Flask, render_template

# built-in
from pathlib import Path

ROOT = Path(__file__).resolve().parent

APP = Flask(
    __name__,
    template_folder=ROOT / "frontend/templates",
    static_folder=ROOT / "frontend/static",
)

# *----------------------------------------------------*
#                         ROUTES
# *----------------------------------------------------*


@APP.route("/")
@APP.route("/home")
def home():
    return render_template("home.html", title="Home")
