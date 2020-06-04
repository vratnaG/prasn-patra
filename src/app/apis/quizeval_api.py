from fastapi import APIRouter
from starlette.responses import JSONResponse
from ..models.request_models import QuizBank, Instructions, QuizShelf
from ..exceptions.service_exceptions import AlreadyExist, InvalidQuizId, DoesNotExist


router = APIRouter()

# TODO: Quiz Evaluation API
@router.get("/user/{user_id}/quizbank/{quiz_id}/evaluate")
async def result_quiz_quizshelf(user_id, quiz_id):
    return {"message": user_id}


@router.post("/user/{user_id}/quizbank/{quiz_id}/evaluate")
async def submit_quiz_quizshelf(user_id, quiz_id):
    return {"message": user_id}


# TODO: Instructions API
@router.get("/user/{user_id}/quizbank/{quiz_id}/instructions")
async def get_quiz_instructions(user_id, quiz_id):
    return {"message": user_id}


@router.post("/user/{user_id}/quizbank/{quiz_id}/instructions")
async def create_quiz_instructions(user_id, quiz_id, instrct: Instructions):
    return {"message": instrct}


@router.put("/user/{user_id}/quizbank/{quiz_id}/instructions")
async def update_quiz_instructions(user_id, quiz_id, instrct: Instructions):
    return {"message": instrct}