from fastapi import APIRouter, Depends
from starlette.responses import JSONResponse
from ..models.request_models import PrasnPatra
from ..services.prasn_patra_service import PrasnPatraService
from ..services.statistics_service import StatsService
from ..exceptions.service_exceptions import AlreadyExist, InvalidQuizId, DoesNotExist, OperationNotPossible
from datetime import datetime
from src.app.auth.auth_service import user_authorize

router = APIRouter()


@router.delete("/user/{user_id}/prasn-patra/{pp_id}/", dependencies=[Depends(user_authorize)])
async def deactivate_quiz_quizbank(user_id, pp_id):
    try:
        return PrasnPatraService.delete_prasn_patra(user_id, pp_id)
    except DoesNotExist:
        return JSONResponse(status_code=204,
                            content={"message": "Prasn Patra Not found"})


@router.post("/user/{user_id}/prasn-patra/", dependencies=[Depends(user_authorize)])
async def create_prasn_patra(user_id, pp: PrasnPatra):

    try:
        response = PrasnPatraService.create_prasn_patra(user_id=user_id, pp=pp)
        return JSONResponse(status_code=201,
                            content=response)
    except AlreadyExist:
        return JSONResponse(status_code=409,
                            content="Quiz Already exist")


@router.put("/user/{user_id}/prasn-patra/{pp_id}/", dependencies=[Depends(user_authorize)])
async def update_prasn_patra(user_id, pp_id, pp: PrasnPatra):

    try:
        response = PrasnPatraService.update_prasn_patra(user_id=user_id, pp_id=pp_id, pp=pp)
        return JSONResponse(status_code=200,
                            content=response)
    except DoesNotExist:
        return JSONResponse(status_code=204,
                            content={"message": "Prasn Patra Not found"})
    except OperationNotPossible:
        return JSONResponse(status_code=209,
                            content={"message": "Prasn Patra Not found"})


@router.post("/user/{user_id}/prasn-patra/{pp_id}/clone/", dependencies=[Depends(user_authorize)])
async def clone_prasn_patra(user_id, pp_id):

    try:
        response = PrasnPatraService.clone_prasn_patra(user_id=user_id, pp_id=pp_id)
        return JSONResponse(status_code=200,
                            content=response)
    except DoesNotExist:
        return JSONResponse(status_code=204,
                            content={"message": "Prasn Patra Not found"})


@router.get("/user/{user_id}/prasn-patra/", dependencies=[Depends(user_authorize)])
async def get_prasn_patra_list(user_id, skip: int = 0, limit: int = 10):

    return PrasnPatraService.get_prasn_patra_list(user_id, skip, limit)


@router.get("/user/{user_id}/prasn-patra/{pp_id}/", dependencies=[Depends(user_authorize)])
async def get_prasn_patra_detail(user_id, pp_id):
    try:
        return PrasnPatraService.get_prasn_patra_detail(user_id, pp_id)
    except DoesNotExist:
        return JSONResponse(status_code=204,
                            content={"message": "Prasn Patra Not found"})


@router.get("/user/{user_id}/prasn-patra/{pp_id}/stats/", dependencies=[Depends(user_authorize)])
async def get_prasn_patra_stats(user_id, pp_id):
    try:
        return PrasnPatraService.stats_time_line(user_id, pp_id)
    except DoesNotExist:
        return JSONResponse(status_code=204,
                            content={"message": "Prasn Patra Not found"})


@router.post("/user/{user_id}/prasn-patra/{pp_id}/publish/", dependencies=[Depends(user_authorize)])
async def publish_prasn_patra(user_id, pp_id):
    try:
        return PrasnPatraService.publish_prasn_patra(user_id, pp_id)
    except DoesNotExist:
        return JSONResponse(status_code=204,
                            content={"message": "Prasn Patra Not found"})
    except OperationNotPossible:
        return JSONResponse(status_code=422,
                            content={"message": "Prasn Patra Not found"})


@router.get("/user/{user_id}/prasn-patra/{pp_id}/key/", dependencies=[Depends(user_authorize)])
async def get_key_prassn_patra(user_id, pp_id):
    # try:
    return PrasnPatraService.get_key_prasn_patra(user_id, pp_id)
    # except Exception as e:
    #     return JSONResponse(status_code=400, content=str(e))


@router.get("/user/{user_id}/summary/prasn-patra/", dependencies=[Depends(user_authorize)])
async def summary(user_id):
    return PrasnPatraService.summary(user_id)


@router.get("/user/{user_id}/prasn-patra/{pp_id}/stats-time-line/", dependencies=[Depends(user_authorize)])
async def stats_time_line(user_id, pp_id, skip: int = 0, limit: int = 20, start_time: datetime = None,
                          end_time: datetime = None):

    try:
        return PrasnPatraService.stats_time_line(user_id, pp_id, skip, limit, start_time, end_time)
    except Exception as e:
        return JSONResponse(status_code=400, content=str(e))

@router.get("/user/{user_id}/prasn-patra/{pp_id}/stats-quiz-count/", dependencies=[Depends(user_authorize)])
async def stats_quiz_uses(user_id, pp_id, start_time: datetime = None, end_time: datetime = None):
    try:
        return PrasnPatraService.stats_quiz_uses(user_id, pp_id, start_time, end_time)
    except Exception as e:
        return JSONResponse(status_code=400, content=str(e))

@router.get("/user/{user_id}/prasn-patra/{pp_id}/candidate-list/", dependencies=[Depends(user_authorize)])
async def stats_time_line(user_id, pp_id, skip: int = 0, limit: int = 20,
                          start_time: datetime = None, end_time: datetime = None):

    try:
        return PrasnPatraService.candidate_list(user_id, pp_id, skip, limit, start_time, end_time)
    except Exception as e:
        return JSONResponse(status_code=400, content=str(e))