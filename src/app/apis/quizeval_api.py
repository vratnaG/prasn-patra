from fastapi import APIRouter, Depends
from starlette.responses import JSONResponse
from ..models.request_models import QuizBank, Instruction, QuizShelf, AnswerSheet, CandidateResponse, UserId
from ..exceptions.service_exceptions import AlreadyExist, InvalidQuizId, DoesNotExist, ResultNotAvailable
from ..services.quizeval_service import QuizProcessor
from ..utils.logger import logger
from src.app.auth.auth_service import user_authorize, user_authenticate

router = APIRouter()

# TODO: Quiz Evaluation API
@router.get("/user/{user_id}/quizbank/{quiz_id}/evaluate", dependencies=[Depends(user_authorize)])
async def result_quiz_quizshelf(user_id, quiz_id):

    try:
        result = QuizProcessor.get_report(quiz_id, user_id)
        return result
    except ResultNotAvailable as e:
        return JSONResponse(status_code=409, content=str(e))
    except Exception as e:
        return JSONResponse(status_code=400, content=str(e))


@router.post("/user/{user_id}/quizbank/{quiz_id}/evaluate", dependencies=[Depends(user_authorize)])
async def submit_quiz_quizshelf(user_id, quiz_id, answers: CandidateResponse):
    logger.info("Evaluating")
    logger.debug(answers)
    quiz = QuizProcessor(quiz_id, answers)
    return quiz.eval_quiz(user_id)


@router.post("/user/{source_user_id}/prasn-patra/{quiz_id}/evaluate/", dependencies=[Depends(user_authenticate)])
async def get_reports(source_user_id, quiz_id, user: UserId):
    try:
        result = QuizProcessor.get_report_for_source(source_user_id, quiz_id, user.userId)
        return result
    except ResultNotAvailable as e:
        return JSONResponse(status_code=409, content=str(e))
    except Exception as e:
        return JSONResponse(status_code=400, content=str(e))
