from ..models.db_models import QuizBank, Quiz
from ..exceptions.service_exceptions import AlreadyExist, InvalidQuizId, DoesNotExist
import datetime
from src.app.connections import db
from src.app.utils.mongo_utils import refactor_object_id


class QuizSearch:
    @classmethod
    def get_prasn_patra(cls, text, offset=0, limit=20):
        look_up = {"$text": {"$search": text}, "deleted": False, "published": False}
        exclude_include = {"sections": 0, "instructions": 0}

        coll = db["prasn_patra"]
        cur = coll.find(look_up, exclude_include).skip(offset).limit(limit)

        response = []
        for doc in cur:
            response.append(
                refactor_object_id(doc)
            )

        return response

    @classmethod
    def get_quizes(cls, text, offset=0, limit=20):
        now = datetime.datetime.utcnow()
        quizes = QuizBank.objects(expire__gt=now, published=True, deleted=False)
        quizes = quizes.search_text(text).skip(offset).limit(limit)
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