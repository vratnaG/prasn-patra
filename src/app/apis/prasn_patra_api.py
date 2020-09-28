from fastapi import APIRouter
from starlette.responses import JSONResponse
from ..models.request_models import PrasnPatra
from ..services.prasn_patra_service import PrasnPatraService
from ..services.statistics_service import StatsService
from ..exceptions.service_exceptions import AlreadyExist, InvalidQuizId, DoesNotExist, OperationNotPossible


router = APIRouter()


@router.post("/user/{user_id}/prasn-patra/")
async def create_prasn_patra(user_id, pp: PrasnPatra):

    try:
        response = PrasnPatraService.create_prasn_patra(user_id=user_id, pp=pp)
        return JSONResponse(status_code=201,
                            content=response)
    except AlreadyExist:
        return JSONResponse(status_code=409,
                            content="Quiz Already exist")


@router.put("/user/{user_id}/prasn-patra/{pp_id}/")
async def update_prasn_patra(user_id, pp_id, pp: PrasnPatra):

    try:
        response = PrasnPatraService.update_prasn_patra(user_id=user_id, pp_id=pp_id, pp=pp)
        return JSONResponse(status_code=200,
                            content=response)
    except DoesNotExist:
        return JSONResponse(status_code=204,
                            content={"message": "Prasn Patra Not found"})


@router.get("/user/{user_id}/prasn-patra/")
async def get_prasn_patra_list(user_id, skip: int = 0, limit: int = 10):

    return PrasnPatraService.get_prasn_patra_list(user_id, skip, limit)


@router.get("/user/{user_id}/prasn-patra/{pp_id}/")
async def get_prasn_patra_detail(user_id, pp_id):
    try:
        return PrasnPatraService.get_prasn_patra_detail(user_id, pp_id)
    except DoesNotExist:
        return JSONResponse(status_code=204,
                            content={"message": "Prasn Patra Not found"})


@router.post("/user/{user_id}/prasn-patra/{pp_id}/publish/")
async def publish_prasn_patra(user_id, pp_id):
    try:
        return PrasnPatraService.publish_prasn_patra(user_id, pp_id)
    except DoesNotExist:
        return JSONResponse(status_code=204,
                            content={"message": "Prasn Patra Not found"})
    except OperationNotPossible:
        return JSONResponse(status_code=422,
                            content={"message": "Prasn Patra Not found"})


@router.get("/user/{user_id}/prasn-patra/{pp_id}/key")
async def get_key_quiz_quizbank(user_id, pp_id):
    try:
        return PrasnPatraService.get_key_prasn_patra(user_id, pp_id)
    except Exception as e:
        return JSONResponse(status_code=400, content=str(e))
