from ..models.db_models import QuizBank
from ..exceptions.service_exceptions import AlreadyExist, InvalidQuizId, DoesNotExist


class QuizSearch:
    @classmethod
    def get_quizes(cls, user_id, offset=0, limit=20):
        quizes = QuizBank.objects(published=True, deleted=False).skip(offset).limit(limit)
        response = []
        try:
            for quiz in quizes:
                response.append(quiz.to_dict())
        except Exception as e:
            print(e)
        # quizes = [quiz.to_dict() for quiz in quizes]
        return response

    @classmethod
    def get_quiz_overview(cls, user_id, quiz_id):
        quiz = QuizBank.objects(id=quiz_id).first()
        if not quiz:
            raise DoesNotExist
        return quiz.overview()