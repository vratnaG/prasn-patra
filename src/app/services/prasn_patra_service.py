from ..models.db_models import QuizBank, Quiz, Language, QuizReport
from ..models.request_models import PrasnPatra, PrasnPatraSettings
from src.app.connections import db
from ..exceptions.service_exceptions import AlreadyExist, InvalidQuizId, DoesNotExist
from ..exceptions.service_exceptions import OperationNotPossible
from src.app.authentication import generate_key
from src.app.utils.mongo_utils import refactor_object_id
from bson import ObjectId
import datetime

db.prasn_patra.create_index([("$**", "text")], default_language='english',language_override="text_language")
pp_bank = "prasn_patra"
pp_reports = "pp_paaridanm"
pp_shelf = "pp_sangrah"
pp_session = "pp_session"


class PrasnPatraService:
    
    @classmethod
    def create_prasn_patra(cls, user_id, pp: PrasnPatra):
        default_settings = PrasnPatraSettings(userId=user_id).dict()

        prasn_patra, questions_count, max_score = cls.refactor_question_ids(pp)
        prasn_patra_dict = prasn_patra.dict()
        prasn_patra_dict["quesCount"] = questions_count
        prasn_patra_dict["maxScore"] = max_score
        prasn_patra_dict["rating"] = "--"

        pp_dict = {**prasn_patra_dict, **default_settings}
        coll = db[pp_bank]
        inserted = coll.insert_one(pp_dict)
        return {"message": "created", "id": str(inserted.inserted_id)}

    @classmethod
    def update_prasn_patra(cls, user_id, pp_id, pp: PrasnPatra):

        # Todo: Quiz can be updated valid update policy like reset attempted, date-validation,
        # Todo: If question are deleted or added in any of language other language quiz will also update
        # Todo: verify valid dates shlould be future dates result announcement/expiry must be grater than publish
        prasn_patra, questions_count, max_score = cls.refactor_question_ids(pp)
        prasn_patra_dict = prasn_patra.dict()
        prasn_patra_dict["quesCount"] = questions_count
        prasn_patra_dict["maxScore"] = max_score

        look_up = {"_id": ObjectId(pp_id), "userId": user_id}
        values = {'$set': prasn_patra_dict}
        exclude_include = {"_id": 1}
        coll = db[pp_bank]

        ppExist = coll.find(look_up, exclude_include)

        if not len(list(ppExist)):
            raise DoesNotExist

        # Quiz is already taken
        if db[pp_shelf].find_one({"ppId": ObjectId(pp_id), "completed": True}):
            raise OperationNotPossible

        result = coll.update_many(look_up, values)
        return {"message": "updated", "documents_updated": result.modified_count}

    @classmethod
    def get_prasn_patra_list(cls, user_id, offset=0, limit=20):
        look_up = {"userId": user_id, "deleted": False}
        exclude_include = {"sections": 0, "instructions": 0, "userId":  0}

        coll = db[pp_bank]
        cur = coll.find(look_up, exclude_include).sort([("createdAt", -1)]).skip(offset).limit(limit)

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
    def clone_prasn_patra(cls, user_id, pp_id):
        look_up = {"_id": ObjectId(pp_id), "userId": user_id}
        coll = db["prasn_patra"]
        doc = coll.find_one(look_up)

        if not doc:
            raise DoesNotExist

        default_settings = PrasnPatraSettings(userId=user_id).dict()

        del doc["_id"]
        doc["title"] = doc["title"] + " Clone"
        pp_dict = {**doc, **default_settings}

        inserted = coll.insert_one(pp_dict)
        return {"message": "cloned", "id": str(inserted.inserted_id)}

    @classmethod
    def get_key_prasn_patra(cls, user_id, pp_id):
        look_up = {"_id": ObjectId(pp_id), "userId": user_id}
        exclude_include = {"title": 1, "createdAt": 1}
        coll = db["prasn_patra"]
        cur = coll.find(look_up, exclude_include)

        result = list(cur)
        if not len(result):
            raise DoesNotExist
        print(result[0])
        data = result[0]["title"]+str(result[0]["createdAt"])
        return {"key": generate_key(data.encode('utf-8'))}

    @classmethod
    def delete_prasn_patra(cls, user_id, pp_id):

        look_up = {"_id": ObjectId(pp_id), "userId": user_id}
        values = {'$set': {"deleted": True}}
        coll = db[pp_bank]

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

        coll = db[pp_bank]
        doc = coll.find_one(look_up)

        if not len(doc):
            raise DoesNotExist
        print(doc)
        valid, error = cls.is_valid_for_publish(doc)
        if valid:
            result = coll.update_many(look_up, values)
            return {"message": "published", "documents_updated": result.modified_count}

        raise OperationNotPossible

    @classmethod
    def refactor_question_ids(cls, quiz):
        qid = 0
        max_score = 0
        for s, section in enumerate(quiz.sections):
            section.id = s+1

            for q, ques in enumerate(section.questions):
                qid += 1
                ques.id = str(qid)
                max_score += float(ques.evaluationScheme.maxScore)
                for o, option in enumerate(ques.options):

                    option.id = o+1
        return quiz, qid, max_score

    @classmethod
    def is_valid_for_publish(cls, doc):
        error = []
        if not len(doc["sections"]):
            error.append({"error_code": "no_data"})
            return False, error
        
        for secId, sec in enumerate(doc["sections"]):
            if not len(sec["questions"]):
                error.append({"error_code": "empty_section", "detaids":{"section": secId}})
                continue
            for qid, ques in enumerate(sec["questions"]):
                if not len(ques["options"]) or not (ques["questionDescription"]["text"] or ques["questionDescription"]["attachments"]):
                    error.append({"error_code": "empty_question", "detaids":{"section": secId, "question": qid}})
                    continue
        if len(error):
            return False, error
        return True, error

    @classmethod
    def summary(cls, user_id):
        look_up = {"userId": user_id, "deleted": False}
        exclude_include = {"_id": 1}

        coll_pp = db[pp_bank]
        total = coll_pp.find(look_up, exclude_include).count()

        look_up["published"] = True
        completed = coll_pp.find(look_up, exclude_include).count()

        return {"completed": completed, "total": total}

    @classmethod
    def stats_time_line(cls, user_id, pp_id, skip: int = 0, limit: int = 20, start_time=None, end_time=None):
        look_up = {'_id': ObjectId(pp_id), "userId": user_id}
        exclude_include = {"protected": 1}

        coll = db[pp_bank]
        pp_exist = coll.find_one(look_up, exclude_include)

        if not pp_exist:
            raise DoesNotExist
        look_up = {"ppId": pp_id}
        exclude_include = {"initiatedAt": 1}
        if pp_exist["protected"]:
            exclude_include["userId"] = 1

        if start_time:
            look_up["initiatedAt"] = {"$gte": start_time}

        if end_time:
            if "initiatedAt" in look_up:
                look_up["initiatedAt"]["$lt"] = end_time
            else:
                look_up["initiatedAt"] = {"$lt": end_time}

        print(look_up)

        coll = db[pp_session]
        total_count = coll.find(look_up, exclude_include).count()
        cur = coll.find(look_up, exclude_include).skip(skip).limit(limit)
        data = []

        for doc in cur:
            data.append(
                refactor_object_id(doc)
            )

        return {"total": total_count, "data": data}

    @classmethod
    def stats_quiz_uses(cls,user_id,pp_id,start_date=None,end_date=None):

        col =db[pp_session]
        res = col.aggregate( [
        { 
            '$match': { 
            'ppId': pp_id,
            'initiatedAt':{'$gte': start_date, '$lte': end_date }          
            } ,
        },
        { 
            '$group': { 
            '_id': { 'dateYMD': { 
            '$dateFromParts' : {
                'year': { '$year': "$initiatedAt" }, 
                'month': { '$month': "$initiatedAt" }, 
                'day': { '$dayOfMonth': "$initiatedAt" }
            }
        } }, 
        'count': { '$sum': 1 } 
        } 
        },
        { 
        '$sort': { "_id.dateYMD" : -1 } 
        },
        { 
        '$project': { 
        '_id': 0, 
        'count': 1, 
        'dateDMY': { '$dateToString': { 'date': "$_id.dateYMD", 'format': "%d-%m-%Y" } } 
        } 
        }
        ] ) 
        print("!!!!!")
        return list(res)


    @classmethod
    def candidate_list(cls, user_id, pp_id, skip: int = 0, limit: int = 20, start_time=None, end_time=None):
        look_up = {'_id': ObjectId(pp_id), "userId": user_id}
        exclude_include = {"protected": 1}

        coll = db[pp_bank]
        pp_exist = coll.find_one(look_up, exclude_include)

        if not pp_exist:
            raise DoesNotExist
        look_up = {"ppId": pp_id, }
        exclude_include = {"initiatedAt": 1, "completed": 1}
        if pp_exist["protected"]:
            exclude_include["userId"] = 1

        if start_time:
            look_up["initiatedAt"] = {"$gte": start_time}

        if end_time:
            if "initiatedAt" in look_up:
                look_up["initiatedAt"]["$lt"] = end_time
            else:
                look_up["initiatedAt"] = {"$lt": end_time}

        coll = db[pp_session]
        total_count = coll.find(look_up, exclude_include).count()
        cur = coll.find(look_up, exclude_include).skip(skip).limit(limit)
        data = []
        candidate_ids =  []
        for doc in cur:
            candidate_ids.append(ObjectId(doc["userId"]))
            data.append(
                refactor_object_id(doc)
            )
        print(candidate_ids)

        profiles = db['user_profile'].find({'_id': {'$in': candidate_ids}}, {'_id': 1, 'avatarUrl': 1, 'name': 1})
        profiles_dict = {}
        for item in profiles:
            profiles_dict[str(item["_id"])] = item
        print(profiles_dict)

        for item in data:
            item["userName"] = profiles_dict[item["userId"]]["name"]
            item["userAvatarUrl"] = profiles_dict[item["userId"]]["avatarUrl"]


        return data












