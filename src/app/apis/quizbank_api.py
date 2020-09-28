from fastapi import APIRouter
from starlette.responses import JSONResponse
from ..models.request_models import QuizBank
from ..services.quizbank_service import QuizBankService
from ..services.statistics_service import StatsService
from ..exceptions.service_exceptions import AlreadyExist, InvalidQuizId, DoesNotExist


router = APIRouter()

# TODO: Quiz Bank API
@router.post("/user/{user_id}/quizbank")
async def create_quiz(user_id, quiz: QuizBank):

    try:
        response = QuizBankService.create_quiz(user_id=user_id, quiz_bank=quiz)
        return JSONResponse(status_code=201,
                            content=response)
    except AlreadyExist:
        return JSONResponse(status_code=409,
                            content="Quiz Already exist")
    except InvalidQuizId:
        return JSONResponse(status_code=409,
                            content="Invalid quiz code No quiz exist with code={}".format(quiz.quiz.code))


@router.put("/user/{user_id}/quizbank/{quiz_id}")
async def put_quizbank(user_id, quiz_id, quizbank: QuizBank):

    try:
        return QuizBankService.update_quiz(user_id, quiz_id, quizbank)
    except Exception as e:
        return JSONResponse(status_code=400, content=str(e))


@router.get("/user/{user_id}/quizbank")
async def get_quizbank(user_id, skip: int = 0, limit: int = 10):

    return QuizBankService.get_quizbank(user_id, skip, limit)


@router.get("/user/{user_id}/quizbank/{quiz_id}")
async def get_quiz_quizbank(user_id, quiz_id):

    try:
        return QuizBankService.get_quiz_quizbank(user_id, quiz_id)
    except Exception as e:
        return JSONResponse(status_code=204, content=str(e))


@router.delete("/user/{user_id}/quizbank/{quiz_id}")
async def deactivate_quiz_quizbank(user_id, quiz_id):
    try:
        return QuizBankService.delete_quiz_quizbank(user_id, quiz_id)
    except Exception as e:
        return JSONResponse(status_code=400, content=str(e))


@router.get("/user/{user_id}/quizbank/{quiz_id}/key")
async def get_key_quiz_quizbank(user_id, quiz_id):
    try:
        return QuizBankService.get_key_quiz_quizbank(user_id, quiz_id)
    except Exception as e:
        return JSONResponse(status_code=400, content=str(e))


@router.get("/user/{user_id}/summary/quizbank")
async def summary_quiz_quizbank(user_id):
    return QuizBankService.summary(user_id)


@router.get("/user/{user_id}/summary/quizbank/{quiz_id}/stats")
async def stats_quiz_quizbank(user_id, quiz_id):
    return StatsService.get_stats_summary(user_id, quiz_id)