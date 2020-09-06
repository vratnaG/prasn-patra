from ..models.db_models import QuizBank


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