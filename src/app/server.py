from fastapi import FastAPI
from .auth import auth
from .setting import APP_NAME, APP_DESCRIPTION, APP_VERSION, API_PREFIX
from .apis import core_api, prasn_patra_shelf_api, quizbank_api, quizeval_api,\
    tags_api, instructions_api, prasn_patra_search_api, profile_api, prasn_patra_api
from starlette.middleware.cors import CORSMiddleware
from .connections import connect_mongodb

db = connect_mongodb()


app = FastAPI(
    title=APP_NAME,
    description=APP_DESCRIPTION,
    version=APP_VERSION,
    openapi_prefix=API_PREFIX
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(
    auth.router,
    tags=["Auth"],
)

app.include_router(
    prasn_patra_api.router,
    tags=["Prasn-Patra"],
)

app.include_router(
    core_api.router,
    tags=["Core"],
)

app.include_router(
    profile_api.router,
    tags=["Profile"],
)


app.include_router(
    prasn_patra_shelf_api.router,
    tags=["Prasn Patra Shelf"],
)
# app.include_router(
#     quizbank_api.router,
#     tags=["Quiz Bank"],
# )

# app.include_router(
#     tags_api.router,
#     tags=["Quiz Tag"],
# )
#
# app.include_router(
#     instructions_api.router,
#     tags=["Instructions"],
# )

app.include_router(
    quizeval_api.router,
    tags=["Quiz Evaluate"],
)

app.include_router(
    prasn_patra_search_api.router,
    tags=["Search"],
)