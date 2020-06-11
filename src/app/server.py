from fastapi import FastAPI
from .setting import APP_NAME, APP_DESCRIPTION, APP_VERSION, API_PREFIX
from .apis import core_api, quizshelf_api, quizbank_api, quizeval_api, tags_api, instructions_api
from .connections import connect_mongodb

db = connect_mongodb()


app = FastAPI(
    title=APP_NAME,
    description=APP_DESCRIPTION,
    version=APP_VERSION,
    openapi_prefix=API_PREFIX
)

app.include_router(
    core_api.router,
    tags=["Core"],
)

app.include_router(
    quizbank_api.router,
    prefix=API_PREFIX,
    tags=["Quiz Bank"],
)
app.include_router(
    quizshelf_api.router,
    prefix=API_PREFIX,
    tags=["Quiz Shelf"],
)


app.include_router(
    tags_api.router,
    prefix=API_PREFIX,
    tags=["Quiz Tag"],
)

app.include_router(
    instructions_api.router,
    prefix=API_PREFIX,
    tags=["Instructions"],
)

app.include_router(
    quizeval_api.router,
    prefix=API_PREFIX,
    tags=["Quiz Evaluate"],
)