from ..models.db_models import QuizBank, Quiz
from ..exceptions.service_exceptions import AlreadyExist, InvalidQuizId, DoesNotExist
import datetime
from src.app.connections import db
from src.app.utils.mongo_utils import refactor_object_id
from bson import ObjectId


class QuizSearch:
    @classmethod
    def get_prasn_patra(cls, text, offset=0, limit=20):
        look_up = {"deleted": False, "published": True, "expire": {"$gt": datetime.datetime.utcnow()}}
        exclude_include = {"sections": 0, "instructions": 0}

        text = text.strip()
        if text:
            look_up["$text"] = {"$search": text}

        coll = db["prasn_patra"]
        cur = coll.find(look_up, exclude_include).skip(offset).limit(limit)

        response = []
        for doc in cur:
            response.append(
                refactor_object_id(doc)
            )
        if not len(response):
            raise DoesNotExist
        return response

    @classmethod
    def get_prasn_patra_overview(cls, user_id, pp_id):
        look_up = {"_id": ObjectId(pp_id)}
        exclude_include = {"shuffle": 0, "autoEvaluate": 0, "userId": 0, "sections": 0}

        coll = db["prasn_patra"]
        cur = coll.find(look_up, exclude_include)

        result = list(cur)
        if not len(result):
            raise DoesNotExist

        doc = result[0]
        return refactor_object_id(doc)