import os
from dotenv import load_dotenv

# Load env file specified by DOTENV_FILE. No fallbacks per project convention.
dotenv_path = os.environ["DOTENV_FILE"]
load_dotenv(dotenv_path)

MONGO_CONNECTION_URL: str = os.environ["MONGO_CONNECTION_URL"]
DATABASE: str = os.environ["DATABASE"]
TABLE_DREAMS: str = os.environ["TABLE_DREAMS"]

