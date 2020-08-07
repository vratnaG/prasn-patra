from ..setting import APP_NAME, APP_DESCRIPTION, APP_VERSION
from fastapi import APIRouter
from ..models.db_models import Language
from ..mocs.languages import languages
from fastapi import File, Form

router = APIRouter()

@router.post("/files/")
async def create_file(file: bytes = File(...), token: str = Form(...)):
    return {"file_size": len(file), "token": token}

@router.get("/")
async def root():
    return {"title": APP_NAME, "description": APP_DESCRIPTION}


@router.get("/live")
async def health():
    return {"title": APP_NAME, "description": APP_DESCRIPTION, "health": "100%"}


@router.get("/language")
async def get_language():
    if not Language.objects().count():
        for language in languages:
            Language(code=language['code'], name=language["name"], displayName=language["nativeName"]).save()
    return Language.objects().first().to_dict()

