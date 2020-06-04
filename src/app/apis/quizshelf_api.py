from fastapi import APIRouter
from starlette.responses import JSONResponse
from ..models.request_models import QuizShelf
from ..services.quizshelf_service import QuizShelfService as quizshelf_service
from ..exceptions.service_exceptions import AlreadyExist, InvalidQuizId, DoesNotExist


router = APIRouter()

# TODO: Quiz Shelf API
@router.get("/user/{user_id}/quizshelf/")
async def get_quizshelf(user_id):
    return quizshelf_service.get_quizshelf(user_id)


@router.get("/user/{user_id}/quizshelf/{quiz_id}")
async def get_quiz_quizshelf(user_id, quiz_id):
    try:
        return quizshelf_service.get_quiz_quizshelf(user_id, quiz_id)
    except DoesNotExist as e:
        return JSONResponse(status_code=204, content=str(e))


@router.post("/user/{user_id}/quizshelf")
async def add_quiz_quizshelf(user_id, quiz_shelf: QuizShelf):
    try:
        return quizshelf_service.add_quiz_quizshelf(user_id, quiz_shelf)
    except DoesNotExist as e:
        return JSONResponse(status_code=204, content=str(e))


@router.put("/user/{user_id}/quizshelf/{quiz_id}")
async def update_quiz_quizshelf(user_id, quiz_id, quiz_shelf: QuizShelf):
    if quiz_id != quiz_shelf.id:
        return JSONResponse(status_code=409, content="Ambiguous quizId in Body and url")
    try:
        return quizshelf_service.update_quiz_quizshelf(user_id, quiz_shelf)
    except DoesNotExist as e:
        return JSONResponse(status_code=204, content=str(e))


@router.delete("/user/{user_id}/quizshelf/{quiz_id}")
async def delete_quiz_quizshelf(user_id, quiz_id):
    try:
        return quizshelf_service.delete_quiz_quizshelf(user_id, quiz_id)
    except DoesNotExist as e:
        return JSONResponse(status_code=204, content=str(e))

