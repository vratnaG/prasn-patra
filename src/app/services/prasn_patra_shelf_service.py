from ..models.db_models import QuizShelf, QuizBank
from ..exceptions.service_exceptions import DoesNotExist, AlreadyExist, InvalidKey
from ..utils.logger import logger
from src.app.authentication import verify_signature
from bson import ObjectId
from datetime import datetime
from src.app.connections import db
from src.app.utils.mongo_utils import refactor_object_id
from ..models.request_models import QuizShelf, PrasnPatraShelf

pp_sangrah = "pp_sangrah"


class PrasnPatraShelfService:

    @classmethod
    def delete_prasn_patra(cls, user_id, pp_id):

        look_up = {"ppId": ObjectId(pp_id), "userId": user_id}
        exclude_include = {"_id": 1}

        values = {"$set": {"deleted": True}}
        coll_pp = db["prasn_patra"]
        cur = coll_pp.find(look_up, exclude_include)

        result = list(cur)
        if not len(result):
            raise DoesNotExist

        coll = db[pp_sangrah]
        result = coll.update_many(look_up, values)
        return {"message": "deleted", "documents_updated": result.modified_count}

    @classmethod
    def add_prasn_patra_shelf(cls, user_id, prasn_patra, quiz_key=None):
        look_up = {"_id": ObjectId(prasn_patra.ppId)}
        exclude_include = {"_id": 0}

        coll = db["prasn_patra"]
        cur = coll.find(look_up, exclude_include)

        result = list(cur)
        print(result[0])
        if not len(result) or not result[0]["published"] or result[0]["deleted"] or result[0]["expire"] < datetime.utcnow():
            raise DoesNotExist

        if result[0]["protected"]:
            if not quiz_key or not verify_signature(result[0]["title"].encode('utf-8'), quiz_key):
                raise InvalidKey

        look_up = {"ppId": ObjectId(prasn_patra.ppId), "userId": user_id}
        values = {"$set": {"favourite": False, "completed": False, "deleted": False, "created_at": datetime.utcnow()}}
        coll = db[pp_sangrah]
        result = coll.update_many(look_up, values, upsert=True)
        return {"message": "added", "documents_updated": result.modified_count}

    @classmethod
    def get_prasn_patra_list(cls, user_id, offset=0, limit=20):

        look_up = {"userId": user_id, "deleted": False}
        exclude_include = {"userId": 0, "deleted": 0}

        coll = db[pp_sangrah]
        result = coll.find(look_up, exclude_include).skip(offset).limit(limit)

        response = []

        for item in result:
            print(item)
            look_up = {"_id": item["ppId"]}
            exclude_include = {"title": 1, "subTitle": 1, "language": 1, "expire": 1, }

            coll = db["prasn_patra"]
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

        coll = db["prasn_patra"]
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
            cls.add_quiz_quizshelf(user_id, PrasnPatraShelf(**look_up), quiz_key)
        doc = result[0]
        return refactor_object_id(doc)





    @classmethod
    def get_quizshelf(cls, user_id, offset=0, limit=20):
        quiz = QuizShelf.objects(userId=user_id, deleted=False).skip(offset).limit(limit)
        response = []
        for q in quiz:
            response.append(q.to_dict())
        return response

    @classmethod
    def get_quiz_quizshelf(cls, user_id, quiz_id, quiz_key=None):
        quiz = QuizBank.objects(id=quiz_id).first()
        quiz_dict = quiz.to_long_dict()
        if not quiz or not quiz.published or quiz.deleted:
            raise DoesNotExist
        try:
            my_quiz = QuizShelf.objects.get(userId=user_id, quiz=quiz)
        except Exception as e:
            # Add quiz in shelf if not exist
            logger.debug(e)
            if quiz_dict["quiz"]["protected"]:
                if not quiz_key or not verify_signature(quiz_dict["quiz"]["title"].encode('utf-8'), quiz_key):
                    raise InvalidKey
            my_quiz = QuizShelf(userId=user_id, quiz=quiz).save()

        if not my_quiz.completed:
            # Todo: if result not announced
            # Remove Correct Answers
            for section, _ in enumerate(quiz_dict['quiz']["sections"]):
                for question, _ in enumerate(quiz_dict['quiz']["sections"][section]['questions']):
                    for option, _ in enumerate(quiz_dict['quiz']["sections"][section]['questions'][question]["options"]):
                        del quiz_dict['quiz']["sections"][section]['questions'][question]['options'][option]['correctAnswer']
                    del quiz_dict['quiz']["sections"][section]['questions'][question]['answerDescription']

        return quiz_dict

    @classmethod
    def add_quiz_quizshelf(cls, user_id, quizshelf, quiz_key=None):
        # Todo: add unique together user_id, quiz_id
        quiz = QuizBank.objects(id=quizshelf.quizId).first()
        quiz_dict = quiz.to_long_dict()

        if not quiz or not quiz.published or quiz.deleted:
            raise DoesNotExist

        if quiz_dict["quiz"]["protected"]:
            if not quiz_key or not verify_signature(quiz_dict["quiz"]["title"].encode('utf-8'), quiz_key):
                raise InvalidKey
        quiz_exist = QuizShelf.objects(userId=user_id, quiz=quiz).first()
        if quiz_exist:
            if quiz_exist.deleted:
                quiz_exist.update(deleted=False)
                return quiz_exist.to_dict()

            raise AlreadyExist

        response = QuizShelf(userId=user_id,
                             quiz=quiz,
                             favourite=quizshelf.favourite).save()

        return response.to_dict()

    @classmethod
    def update_quiz_quizshelf(cls, user_id, quizshelf):

        quiz = QuizShelf.objects(userId=user_id, quiz__id=quizshelf.quizId).first()
        if not quiz or not quiz.published or quiz.deleted:
            raise DoesNotExist

        quiz.favourite = quizshelf.favourite
        quiz.deleted = quizshelf.deleted

        return quiz.to_dict()

    @classmethod
    def delete_quiz_quizshelf(cls, user_id, quiz_id):

        quiz = QuizShelf.objects(userId=user_id, id=quiz_id, deleted=False).first()
        if not quiz:
            raise DoesNotExist
        quiz.update(deleted=True)

        return "Removed from Quiz Shelf!"

    @classmethod
    def summary(cls, user_id):

        quiz_added = QuizShelf.objects(userId=user_id, completed=True).count()
        quiz_count = QuizShelf.objects(userId=user_id, deleted=False).count()

        return {"completed": quiz_added, "total": quiz_count}
