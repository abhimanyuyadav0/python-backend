from fastapi import FastAPI
from app.api.v1 import api_router
from app.core.config import APP_NAME, APP_VERSION, PORT

app = FastAPI(title=APP_NAME, version=APP_VERSION, port=PORT)
app.include_router(api_router)
