from pathlib import Path
from dotenv import load_dotenv, find_dotenv

load_dotenv(Path(__file__).with_name(".env"))