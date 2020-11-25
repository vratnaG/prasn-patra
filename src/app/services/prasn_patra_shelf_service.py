from ..exceptions.service_exceptions import DoesNotExist, AlreadyExist, InvalidKey
from src.app.authentication import verify_signature
from bson import ObjectId
from datetime import datetime
from src.app.connections import db
from src.app.utils.mongo_utils import refactor_object_id
from ..models.request_models import QuizShelf, PrasnPatraShelf

pp_sangrah = "pp_sangrah"
pp_bank = "prasn_patra"
pp_session = "pp_session"


class PrasnPatraShelfService:

    @classmethod
    def summary(cls, user_id):
        look_up = {"userId": user_id, "deleted": False}
        exclude_include = {"_id": 1}

        coll_pp = db[pp_sangrah]
        total = coll_pp.find(look_up, exclude_include).count()

        look_up["completed"] = True
        completed = coll_pp.find(look_up, exclude_include).count()

        return {"completed": completed, "total": total}

    @classmethod
    def delete_prasn_patra_shelf(cls, user_id, pp_id):

        look_up = {"_id": ObjectId(pp_id), "userId": user_id}
        values = {"$set": {"deleted": True}}

        coll = db[pp_sangrah]
        result = coll.update_many(look_up, values)
        return {"message": "deleted", "documents_updated": result.modified_count}

    @classmethod
    def add_prasn_patra_shelf(cls, user_id, prasn_patra, quiz_key=None):
        look_up = {"_id": ObjectId(prasn_patra.ppId)}
        exclude_include = {"_id": 0}

        coll = db[pp_bank]
        cur = coll.find(look_up, exclude_include)

        result = list(cur)
        print(result[0])
        if not len(result) or not result[0]["published"] or result[0]["deleted"] or result[0]["expire"] < datetime.utcnow():
            raise DoesNotExist

        if result[0]["protected"]:
            data = result[0]["title"]+str(result[0]["createdAt"])
            if not quiz_key or not verify_signature(data.encode('utf-8'), quiz_key):
                raise InvalidKey

        look_up = {"ppId": ObjectId(prasn_patra.ppId), "userId": user_id}
        values = {"$set": {"favourite": False, "completed": False, "deleted": False, "createdAt": datetime.utcnow()}}
        coll = db[pp_sangrah]
        is_added = coll.find_one(look_up)
        if is_added and not is_added["deleted"]:
            raise AlreadyExist

        result = coll.update_many(look_up, values, upsert=True)
        return {"message": "added", "documents_updated": result.modified_count}

    @classmethod
    def get_prasn_patra_list(cls, user_id, offset=0, limit=20):

        look_up = {"userId": user_id, "deleted": False}
        exclude_include = {"userId": 0, "deleted": 0}

        coll = db[pp_sangrah]
        result = coll.find(look_up, exclude_include).sort([("createdAt", -1)]).skip(offset).limit(limit)

        response = []

        for item in result:
            look_up = {"_id": item["ppId"]}
            exclude_include = {"logo": 1, "title": 1, "subTitle": 1, "language": 1, "expire": 1, "completed": 1 }

            coll = db[pp_bank]
            cur = coll.find(look_up, exclude_include)

            for doc in cur:
                response.append(
                    {**refactor_object_id(doc), **refactor_object_id(item)}
                )

        return response

    @classmethod
    def get_prasn_patra(cls, user_id, pp_id, quiz_key=None):

        look_up = {"_id": ObjectId(pp_id)}
        exclude_include = {"sections.questions.answerDescription": 0, "sections.questions.options.correctAnswer": 0}

        coll = db[pp_bank]
        cur = coll.find(look_up, exclude_include)

        result = list(cur)
        if not len(result):
            raise DoesNotExist

        # if not added add
        look_up = {"ppId": ObjectId(pp_id), "userId": user_id}
        exclude_include = {"_id": 1}
        coll = db[pp_sangrah]
        cur = coll.find(look_up, exclude_include)
        if not len(list(cur)):
            pp =  {"ppId": pp_id, "userId": user_id}
            cls.add_prasn_patra_shelf(user_id, PrasnPatraShelf(**pp), quiz_key)

        session_id = cls.session_jwt(user_id, pp_id)
        doc = result[0]
        doc["sessionId"] = session_id
        return refactor_object_id(doc)

    @classmethod
    def get_prasn_patra_answers(cls, user_id, pp_id):

        look_up = {"_id": ObjectId(pp_id)}
        exclude_include = {"sections": 1}

        coll = db[pp_bank]
        cur = coll.find(look_up, exclude_include)

        result = list(cur)
        if not len(result):
            raise DoesNotExist

        # if not added add
        look_up = {"ppId": ObjectId(pp_id), "userId": user_id}
        exclude_include = {"_id": 1}
        coll = db[pp_sangrah]
        cur = coll.find(look_up, exclude_include)
        if not len(list(cur)):
            raise DoesNotExist

        # _ = coll.update_many()
        doc = result[0]
        return refactor_object_id(doc)

    @classmethod
    def session_jwt(cls, user_id, pp_id):
        data = {"userId": user_id, "ppId": pp_id, "initiatedAt": datetime.utcnow(), "completed": False}
        coll = db[pp_session]
        inserted = coll.insert_one(data)
        return str(inserted.inserted_id)