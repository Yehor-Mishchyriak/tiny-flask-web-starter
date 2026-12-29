# external
from dotenv import load_dotenv

# built-in
from pathlib import Path
import os

load_dotenv()
ROOT = Path(__file__).resolve().parent.parent
SECRET_KEY = os.getenv("SECRET_KEY")
APPLICATION_NAME = "FLASK_STARTER"
