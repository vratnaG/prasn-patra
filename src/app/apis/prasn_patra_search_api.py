from fastapi import APIRouter
from starlette.responses import JSONResponse
from ..models.request_models import Tag
from ..services.quizsearch_service import QuizSearch
from ..exceptions.service_exceptions import AlreadyExist, InvalidQuizId, DoesNotExist


router = APIRouter()


@router.get("/user/{user_id}/prasn-patra-search/")
async def search_item(user_id, search: str = None, skip: int = 0, limit: int = 10):
    try:
        return QuizSearch.get_prasn_patra(search, skip, limit)
    except DoesNotExist as e:
        return JSONResponse(status_code=204, content=str(e))


@router.get("/user/{user_id}/quizsearch")
async def read_item(user_id, query: str = None, skip: int = 0, limit: int = 10):

    return QuizSearch.get_quizes(query, skip, limit)


@router.get("/user/{user_id}/overview/{quiz_id}/")
async def overview(user_id, quiz_id):
    return QuizSearch.get_prasn_patra_overview(user_id, quiz_id)

    # try:
    #     return QuizSearch.get_quiz_overview(user_id, quiz_id)
    # except Exception as e:
    #     return JSONResponse(status_code=204, content=str(e))