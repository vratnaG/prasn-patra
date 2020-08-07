from fastapi import APIRouter
from starlette.responses import JSONResponse
from ..models.request_models import Tag
from ..services.quizsearch_service import QuizSearch
from ..exceptions.service_exceptions import AlreadyExist, InvalidQuizId, DoesNotExist


router = APIRouter()

# TODO: Quiz Tags API


@router.get("/user/{user_id}/quizsearch")
async def read_item(user_id, query: str = None, skip: int = 0, limit: int = 10):

    return QuizSearch.get_quizes(user_id, skip, limit)