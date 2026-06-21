import os
from pathlib import Path

# Pull config from environment, fall back to "dev" defaults, but this would have proper config
#TODO: check if more config is needed later, maybe we can encrypt the document and password protect it

SECRET_KEY = os.getenv("SECRET_KEY", "capitec-secret-key")
API_KEY = os.getenv("API_KEY", "demo-api-key")
TOKEN_EXPIRY_MINUTES = int(os.getenv("TOKEN_EXPIRY_MINUTES", "5"))
STORAGE_PATH = Path(os.getenv("STORAGE_PATH", "./data/statements"))
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./data/statements.db") #TODO: probably would have changed this to postgress(just a bias), this should work since postgress will need a whole setup and seperate container
PORT = int(os.getenv("PORT", "9000"))
