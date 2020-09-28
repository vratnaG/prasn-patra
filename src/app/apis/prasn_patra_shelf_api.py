from fastapi import APIRouter, Header
from typing import Optional
from starlette.responses import JSONResponse
from ..models.request_models import QuizShelf, PrasnPatraShelf
from ..services.prasn_patra_shelf_service import PrasnPatraShelfService
from ..exceptions.service_exceptions import AlreadyExist, InvalidQuizId, DoesNotExist, InvalidKey
from bson import ObjectId

router = APIRouter()

@router.post("/user/{user_id}/prasn-patra-shelf/")
async def add_quiz_quizshelf(user_id, quiz_shelf: PrasnPatraShelf, quiz_key: Optional[str] = Header(None)):
    try:
        return PrasnPatraShelfService.add_prasn_patra_shelf(user_id, quiz_shelf, quiz_key)
    except DoesNotExist as e:
        return JSONResponse(status_code=204, content=str(e))
    except AlreadyExist as e:
        return JSONResponse(status_code=409, content="Already exist" + str(e))
    except InvalidKey as e:
        return JSONResponse(status_code=403, content=str(e))


@router.get("/user/{user_id}/prasn-patra-shelf/")
async def get_quizshelf(user_id, skip: int = 0, limit: int = 10):
    return PrasnPatraShelfService.get_prasn_patra_list(user_id, skip, limit)


@router.get("/user/{user_id}/prasn-patra-shelf/{pp_id}/")
async def get_quiz_quizshelf(user_id, quiz_id, quiz_key: Optional[str] = Header(None)):
    try:
        return PrasnPatraShelfService.get_prasn_patra(user_id, quiz_id, quiz_key)
    except DoesNotExist as e:
        return JSONResponse(status_code=204, content=str(e))
    except InvalidKey as e:
        return JSONResponse(status_code=403, content=str(e))

# TODO: Quiz Shelf API
@router.post("/user/{user_id}/quizshelf")
async def add_quiz_quizshelf(user_id, quiz_shelf: QuizShelf, quiz_key: Optional[str] = Header(None)):
    try:
        return PrasnPatraShelfService.add_quiz_quizshelf(user_id, quiz_shelf, quiz_key)
    except DoesNotExist as e:
        return JSONResponse(status_code=204, content=str(e))
    except AlreadyExist as e:
        return JSONResponse(status_code=409, content="Already exist" + str(e))
    except InvalidKey as e:
        return JSONResponse(status_code=403, content=str(e))


@router.put("/user/{user_id}/quizshelf/{quiz_id}")
async def update_quiz_quizshelf(user_id, quiz_id, quiz_shelf: QuizShelf):
    if quiz_id != quiz_shelf.id:
        return JSONResponse(status_code=409, content="Ambiguous quizId in Body and url")
    try:
        return PrasnPatraShelfService.update_quiz_quizshelf(user_id, quiz_shelf)
    except DoesNotExist as e:
        return JSONResponse(status_code=204, content=str(e))


@router.get("/user/{user_id}/quizshelf")
async def get_quizshelf(user_id, skip: int = 0, limit: int = 10):
    return PrasnPatraShelfService.get_quizshelf(user_id, skip, limit)


@router.get("/user/{user_id}/quizshelf/{quiz_id}")
async def get_quiz_quizshelf(user_id, quiz_id, quiz_key: Optional[str] = Header(None)):
    try:
        return PrasnPatraShelfService.get_quiz_quizshelf(user_id, quiz_id, quiz_key)
    except DoesNotExist as e:
        return JSONResponse(status_code=204, content=str(e))
    except InvalidKey as e:
        return JSONResponse(status_code=403, content=str(e))


@router.delete("/user/{user_id}/quizshelf/{quiz_id}")
async def delete_quiz_quizshelf(user_id, quiz_id):
    try:
        return PrasnPatraShelfService.delete_quiz_quizshelf(user_id, quiz_id)
    except DoesNotExist as e:
        return JSONResponse(status_code=204, content= str(e))


@router.get("/user/{user_id}/summary/quizshelf")
async def summary_quiz_quizbank(user_id):
    return PrasnPatraShelfService.summary(user_id)