import uvicorn
from fastapi import FastAPI
from .setting import APP_NAME, APP_DESCRIPTION, APP_VERSION
from .apis import core_api, prasn_patra_api
from .connections import connect_mongodb

db = connect_mongodb()


app = FastAPI(
    title=APP_NAME,
    description=APP_DESCRIPTION,
    version=APP_VERSION,
    # openapi_prefix=OPENAPI_PREFIX
)

app.include_router(
    core_api.router,
    tags=["Core"],
)

app.include_router(
    prasn_patra_api.router,
    prefix="/prasn-patra",
    tags=["Prasn Patra"],
)
