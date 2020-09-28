from ..models.db_models import QuizBank, Quiz, Language, QuizReport
from ..models.request_models import PrasnPatra, PrasnPatraSettings
from src.app.connections import db
from ..exceptions.service_exceptions import AlreadyExist, InvalidQuizId, DoesNotExist
from ..exceptions.service_exceptions import OperationNotPossible
from src.app.authentication import generate_key
from src.app.utils.mongo_utils import refactor_object_id
import datetime
from bson import json_util, ObjectId
import json

db.prasn_patra.create_index([("$**", "text")], default_language='english',language_override="text_language")



class PrasnPatraService:

    @classmethod
    def create_prasn_patra(cls, user_id, pp: PrasnPatra):
        default_settings = PrasnPatraSettings(userId=user_id).dict()
        prasn_patra_dict = pp.dict()
        pp_dict = {**prasn_patra_dict, **default_settings}
        coll = db["prasn_patra"]
        inserted = coll.insert_one(pp_dict)
        return {"message": "created", "id": str(inserted.inserted_id)}

    @classmethod
    def update_prasn_patra(cls, user_id, pp_id, pp: PrasnPatra):

        # Todo: Quiz can be updated valid update policy like reset attempted, date-validation,
        # Todo: If question are deleted or added in any of language other language quiz will also update
        # Todo: verify valid dates shlould be future dates result announcement/expiry must be grater than publish
        prasn_patra = cls.refactor_question_ids(pp)
        prasn_patra_dict = prasn_patra.dict()

        look_up = {"_id": ObjectId(pp_id), "userId": user_id}
        values = {'$set': prasn_patra_dict}
        exclude_include = {"_id": 1}
        coll = db["prasn_patra"]

        ppExist = coll.find(look_up, exclude_include)

        if not len(list(ppExist)):
            raise DoesNotExist

        # Quiz is already taken
        if QuizReport.objects(quizBank=pp_id):
            raise OperationNotPossible

        result = coll.update_many(look_up, values)
        return {"message": "updated", "documents_updated": result.modified_count}

    @classmethod
    def get_prasn_patra_list(cls, user_id, offset=0, limit=20):
        look_up = {"userId": user_id, "deleted": False}
        exclude_include = {"sections": 0, "instructions": 0, "userId":  0}

        coll = db["prasn_patra"]
        cur = coll.find(look_up, exclude_include).skip(offset).limit(limit)

        response = []
        for doc in cur:

            response.append(
                refactor_object_id(doc)
            )

        return response


    @classmethod
    def get_prasn_patra_detail(cls, user_id, pp_id):
        look_up = {"_id": ObjectId(pp_id), "userId": user_id}
        exclude_include = {"shuffle": 0, "autoEvaluate": 0, "userId":  0}

        coll = db["prasn_patra"]
        cur = coll.find(look_up, exclude_include)

        result = list(cur)
        if not len(result):
            raise DoesNotExist

        doc = result[0]
        return refactor_object_id(doc)

    @classmethod
    def get_key_prasn_patra(cls, user_id, pp_id):
        look_up = {"_id": ObjectId(pp_id), "userId": user_id}
        exclude_include = {"title": 1}
        coll = db["prasn_patra"]
        cur = coll.find(look_up, exclude_include)

        result = list(cur)
        if not len(result):
            raise DoesNotExist

        return {"key": generate_key(result[0]["title"].encode('utf-8'))}

    @classmethod
    def delete_prasn_patra(cls, user_id, pp_id):

        look_up = {"_id": ObjectId(pp_id), "userId": user_id}
        values = {'$set': {"deleted": True}}
        coll = db["prasn_patra"]

        ppExist = coll.find(look_up, {})

        if not len(list(ppExist)):
            raise DoesNotExist

        result = coll.update_many(look_up, values)
        return {"message": "removed", "documents_updated": result.modified_count}

    @classmethod
    def publish_prasn_patra(cls, user_id, pp_id):
        look_up = {"_id": ObjectId(pp_id), "userId": user_id}
        exclude_include = {}
        values = {"$set": {"published": True}}

        coll = db["prasn_patra"]
        cur = coll.find(look_up, exclude_include)

        result = list(cur)
        if not len(result):
            raise DoesNotExist

        doc = result[0]
        valid, error = cls.is_valid_for_publish(doc)
        if valid:
            result = coll.update_many(look_up, values)
            return {"message": "published", "documents_updated": result.modified_count}

        raise OperationNotPossible


    @classmethod
    def refactor_question_ids(cls, quiz):
        qid = 0
        for s, section in enumerate(quiz.sections):
            section.id = s+1

            for q, ques in enumerate(section.questions):
                qid += 1
                ques.id = str(qid)

                for o, option in enumerate(ques.options):

                    option.id = o+1
        return quiz


    @classmethod
    def is_valid_for_publish(cls, doc):
        return True, False


    @classmethod
    def summary(cls, user_id):
        total = QuizBank.objects(userId=user_id, deleted=False).count()
        quiz_count = QuizBank.objects(userId=user_id, deleted=False, published=True).count()
        return {"published": quiz_count, "total": total}