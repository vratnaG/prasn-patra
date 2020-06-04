from fastapi import APIRouter
from starlette.responses import JSONResponse
from ..models.request_models import QuizBank
from ..services.quizbank_service import QuizBankService as quizbank_Service
from ..exceptions.service_exceptions import AlreadyExist, InvalidQuizId, DoesNotExist


router = APIRouter()


@router.get("/")
async def root():
    return {"message": "Prasn Patra is live. Be Prepare to evolve."}

# TODO: Quiz Bank API
@router.post("/user/{user_id}/quizbank")
async def create_quiz(user_id, quiz: QuizBank):

    try:
        response = quizbank_Service.create_quiz(user_id=user_id, quiz_bank=quiz)
        return JSONResponse(status_code=201,
                            content=response)
    except AlreadyExist:
        return JSONResponse(status_code=409,
                            content="Quiz Already exist")
    except InvalidQuizId:
        return JSONResponse(status_code=409,
                            content="Invalid quiz code No quiz exist with code={}".format(quiz.quiz.code))


@router.get("/user/{user_id}/quizbank")
async def get_quizbank(user_id):

    return quizbank_Service.get_quizbank(user_id)


@router.put("/user/{user_id}/quizbank/{quiz_id}")
async def put_quizbank(user_id, quiz_id, quizbank: QuizBank):

    try:
        return quizbank_Service.update_quiz(user_id, quiz_id, quizbank)
    except Exception as e:
        return JSONResponse(status_code=400, content=str(e))


@router.get("/user/{user_id}/quizbank/{quiz_id}")
async def get_quiz_quizbank(user_id, quiz_id):

    try:
        return quizbank_Service.get_quiz_quizbank(user_id, quiz_id)
    except Exception as e:
        return JSONResponse(status_code=204, content=str(e))


@router.delete("/user/{user_id}/quizbank/{quiz_id}")
async def deactivate_quiz_quizbank(user_id, quiz_id):
    try:
        return quizbank_Service.delete_quiz_quizbank(user_id, quiz_id)
    except Exception as e:
        return JSONResponse(status_code=400, content=str(e))