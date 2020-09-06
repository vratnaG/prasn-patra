from ..models.db_models import QuizShelf, QuizBank
from ..exceptions.service_exceptions import DoesNotExist, AlreadyExist, InvalidKey
from ..utils.logger import logger
from src.app.authentication import verify_signature, generate_key


class QuizShelfService:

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
        quiz_count = QuizShelf.objects(userId=user_id, completed=True).count()

        return {"completed": quiz_count, "total": quiz_added}
