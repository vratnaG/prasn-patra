from ..models.db_models import QuizBank


class QuizSearch:
    @classmethod
    def get_quizes(cls, user_id, offset=0, limit=20):
        quizes = QuizBank.objects(published=True, deleted=False).skip(offset).limit(limit)
        quizes = [quiz.to_dict() for quiz in quizes]
        return quizes