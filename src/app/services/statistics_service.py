from ..models.db_models import QuizShelf, QuizBank
from ..exceptions.service_exceptions import DoesNotExist, AlreadyExist, InvalidKey
from ..utils.logger import logger
from src.app.authentication import verify_signature, generate_key


class StatsService:
    @classmethod
    def get_stats_summary(cls, user_id, quiz_id):
        quiz = QuizBank.objects(userId=user_id, id=quiz_id, published=True).first()
        quiz = QuizShelf.objects(quiz=quiz)

        stats = {
            "views": quiz.count(),
            "taken": quiz.filter(completed=True).count(),
        }

        return stats
