import os
from pathlib import Path

# Pull config from environment, fall back to "dev" defaults, but this would have proper config
SECRET_KEY = os.getenv("SECRET_KEY", "this will use a proper key in production")
API_KEY = os.getenv("API_KEY", "demo-api-key")
TOKEN_EXPIRY_MINUTES = int(os.getenv("TOKEN_EXPIRY_MINUTES", "5"))
STORAGE_PATH = Path(os.getenv("STORAGE_PATH", "/data/statements"))
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:////data/statements.db") #TODO: probably would have changed this to postgress(just a bias)
