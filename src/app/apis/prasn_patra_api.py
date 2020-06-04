from fastapi import APIRouter
from starlette.responses import JSONResponse
from ..models.request_models import QuizBank
from ..services.quiz_service import PrasnPatra as prasnpatra
import json
from ..exceptions.service_exceptions import AlreadyExist, InvalidQuizId, DoesNotExist

router = APIRouter()


@router.get("/")
async def root():
    return {"message": "Ready for your question paper"}

# prasn patra creater
@router.post("/user/{user_id}/quizbank")
async def create_quiz(user_id, quiz: QuizBank):
    # data = quiz.dict(exclude={'questions': {'__all__': {'options': {'__all__': {'correctAnswer'}}}}})
    try:
        response = prasnpatra.create_quiz(user_id=user_id, quiz_bank=quiz)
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
    return prasnpatra.get_quizbank(user_id)


@router.put("/user/{user_id}/quizbank/{quiz_id}")
async def put_quizbank(user_id, quiz_id, quizbank: QuizBank):
    return prasnpatra.update_quiz(user_id, quiz_id, quizbank)

    try:
        return prasnpatra.update_quiz(user_id, quiz_id, quizbank)
    except Exception as e:
        return JSONResponse(status_code=400, content=str(e))


@router.get("/user/{user_id}/quizbank/{quiz_id}")
async def get_quiz_quizbank(user_id, quiz_id):
    try:
        return prasnpatra.get_quiz_quizbank(user_id, quiz_id)
    except Exception as e:
        return JSONResponse(status_code=204, content=str(e))

@router.delete("/user/{user_id}/quizbank/{quiz_id}")
async def deactivate_quiz_quizbank(user_id, quiz_id):
    try:
        return prasnpatra.delete_quiz_quizbank(user_id, quiz_id)
    except Exception as e:
        return JSONResponse(status_code=400, content=str(e))
# audince
@router.get("/user/{user_id}/quizshelf/")
async def get_quizshelf(user_id):
    return {"message": "Question paper exam view fetching"}


@router.get("/user/{user_id}/quizshelf/{quiz_id}")
async def get_quiz_quizshelf(user_id, prasn_patra_id):
    return {"message": "Question paper exam view fetching"}


# submit test for evaluation
@router.post("/user/{user_id}/quizshelf/")
async def enroll_quiz_quizshelf(user_id, prasn_patra_id):
    return {"message": "Question paper exam view fetching"}


@router.post("/user/{user_id}/evaluation/{quiz_id}/")
async def submit_quiz_quizshelf(user_id, prasn_patra_id):
    return {"message": "Question paper exam view fetching"}


@router.get("/user/{user_id}/evaluation/{quiz_id}/")
async def get_result_quiz(user_id, prasn_patra_id):
    return {"message": "Question paper exam view fetching"}


# @router.get("/user/<user_id>/quizshelf/<prasn_patra_id>/result")
# async def get_result_quiz(user_id, prasn_patra_id):
#     return {"message": "Question paper exam view fetching"}