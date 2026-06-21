import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.config import STORAGE_PATH, PORT
from app.database import Base, engine
from app.routes import router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
log = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # runs once on startup, also create tables and makes sure the upload directory exists
    Base.metadata.create_all(bind=engine)
    STORAGE_PATH.mkdir(parents=True, exist_ok=True)
    log.info("Database initialised, storage directory ready at %s", STORAGE_PATH)
    yield


app = FastAPI(
    title="Secure File Statement Delivery",
    version="1.0.0",
    lifespan=lifespan,
)
app.include_router(router)


@app.get("/health")
def health():
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=PORT, reload=True)