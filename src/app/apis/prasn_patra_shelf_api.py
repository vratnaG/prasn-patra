from fastapi import APIRouter, Header, Depends
from typing import Optional
from starlette.responses import JSONResponse
from ..models.request_models import QuizShelf, PrasnPatraShelf
from ..services.prasn_patra_shelf_service import PrasnPatraShelfService
from ..exceptions.service_exceptions import AlreadyExist, InvalidQuizId, DoesNotExist, InvalidKey
from src.app.auth.auth_service import user_authorize
from bson import ObjectId

router = APIRouter()

@router.post("/user/{user_id}/prasn-patra-shelf/", dependencies=[Depends(user_authorize)])
async def add_prasn_patra(user_id, quiz_shelf: PrasnPatraShelf, quiz_key: Optional[str] = Header(None)):
    try:
        return PrasnPatraShelfService.add_prasn_patra_shelf(user_id, quiz_shelf, quiz_key)
    except DoesNotExist as e:
        return JSONResponse(status_code=204, content=str(e))
    except AlreadyExist as e:
        return JSONResponse(status_code=208, content="Already exist" + str(e))
    except InvalidKey as e:
        return JSONResponse(status_code=403, content=str(e))


@router.get("/user/{user_id}/prasn-patra-shelf/", dependencies=[Depends(user_authorize)])
async def get_prasn_patra_list(user_id, skip: int = 0, limit: int = 10):
    return PrasnPatraShelfService.get_prasn_patra_list(user_id, skip, limit)


@router.get("/user/{user_id}/prasn-patra-shelf/{pp_id}/", dependencies=[Depends(user_authorize)])
async def get_prasn_patra(user_id, pp_id, quiz_key: Optional[str] = Header(None)):
    try:
        return PrasnPatraShelfService.get_prasn_patra(user_id, pp_id, quiz_key)
    except DoesNotExist as e:
        return JSONResponse(status_code=204, content=str(e))
    except InvalidKey as e:
        return JSONResponse(status_code=403, content=str(e))


@router.get("/user/{user_id}/prasn-patra-shelf/{pp_id}/answers/", dependencies=[Depends(user_authorize)])
async def get_prasn_patra_answers(user_id, pp_id):
    try:
        return PrasnPatraShelfService.get_prasn_patra_answers(user_id, pp_id)
    except DoesNotExist as e:
        return JSONResponse(status_code=204, content=str(e))
    except InvalidKey as e:
        return JSONResponse(status_code=403, content=str(e))


@router.get("/user/{user_id}/summary/prasn-patra-shelf/", dependencies=[Depends(user_authorize)])
async def summary(user_id):
    return PrasnPatraShelfService.summary(user_id)


@router.delete("/user/{user_id}/prasn-patra-shelf/{pp_id}/", dependencies=[Depends(user_authorize)])
async def delete(user_id, pp_id):
    return PrasnPatraShelfService.delete_prasn_patra_shelf(user_id, pp_id)
