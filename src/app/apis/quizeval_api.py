from fastapi import APIRouter
from starlette.responses import JSONResponse
from ..models.request_models import QuizBank, Instruction, QuizShelf, AnswerSheet
from ..exceptions.service_exceptions import AlreadyExist, InvalidQuizId, DoesNotExist
from ..services.quizeval_service import QuizProcessor
from ..utils.logger import logger

router = APIRouter()

# TODO: Quiz Evaluation API
@router.get("/user/{user_id}/quizbank/{quiz_id}/evaluate")
async def result_quiz_quizshelf(user_id, quiz_id):
    quiz = QuizProcessor(quiz_id, {})
    result = quiz.get_report(user_id)
    return result


@router.post("/user/{user_id}/quizbank/{quiz_id}/evaluate")
async def submit_quiz_quizshelf(user_id, quiz_id, answers: dict):
    logger.info("Evaluating")
    logger.debug(answers)
    quiz = QuizProcessor(quiz_id, answers)
    return quiz.eval_quiz(user_id)
