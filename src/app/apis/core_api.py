from ..setting import APP_NAME, APP_DESCRIPTION, APP_VERSION
from fastapi import APIRouter
from ..models.db_models import Language
from ..mocs.languages import languages
from fastapi import File, Form
from ..connections import fs
from starlette.responses import StreamingResponse
import io
from bson import ObjectId

router = APIRouter()
r = {}
# fs = {}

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


@router.post("/imagestore/")
async def create_file(file: bytes = File(...), filename: str = Form(...)):
    id = fs.put(file, filename=filename)
    print(id)
    return {"file_size": len(file), "filename": filename, "url": str(id)}


@router.get("/imagestore/{file_id}")
def image_endpoint(file_id: str):
    f = fs.get(ObjectId(file_id))
    return StreamingResponse(io.BytesIO(f.read()), media_type="image/png")