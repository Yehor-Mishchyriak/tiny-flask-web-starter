# *----------------------------------------------------*
#                        IMPORTS
# *----------------------------------------------------*

# external
from flask import Flask, render_template

# built-in
from pathlib import Path

# local
from . import ROOT, SECRET_KEY
from .logging_util import configure_logging

# *----------------------------------------------------*
#                      APP & CONFIG
# *----------------------------------------------------*

APP = Flask(
    __name__,
    template_folder=ROOT / "frontend/templates",
    static_folder=ROOT / "frontend/static",
)

APP.config["SECRET_KEY"] = SECRET_KEY
configure_logging(Path(APP.instance_path) / "logs")

# *----------------------------------------------------*
#                         ROUTES
# *----------------------------------------------------*


@APP.route("/")
@APP.route("/home")
def home():
    return render_template("home.html", title="Home")
