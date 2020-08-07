from ..models.db_models import QuizShelf, QuizBank
from ..exceptions.service_exceptions import DoesNotExist, AlreadyExist
from ..utils.logger import logger


class QuizShelfService:

    @classmethod
    def get_quizshelf(cls, user_id, offset=0, limit=20):
        quiz = QuizShelf.objects(userId=user_id, deleted=False).skip(offset).limit(limit)
        response = []
        for q in quiz:
            response.append(q.to_dict())
        return response

    @classmethod
    def get_quiz_quizshelf(cls, user_id, quiz_id):
        quiz = QuizBank.objects(id=quiz_id).first()
        if not quiz or not quiz.published or quiz.deleted:
            raise DoesNotExist
        try:
            my_quiz = QuizShelf.objects.get(userId=user_id, quiz=quiz)
        except Exception as e:
            logger.debug(e)
            my_quiz = QuizShelf(userId=user_id, quiz=quiz).save()

        quiz_dict = quiz.to_long_dict()
        if not my_quiz.completed:
            # Todo: if result not announced
            for section, _ in enumerate(quiz_dict['quiz']["sections"]):
                for question, _ in enumerate(quiz_dict['quiz']["sections"][section]['questions']):
                    for option, _ in enumerate(quiz_dict['quiz']["sections"][section]['questions'][question]["options"]):
                        del quiz_dict['quiz']["sections"][section]['questions'][question]['options'][option]['correctAnswer']
                    del quiz_dict['quiz']["sections"][section]['questions'][question]['answerDescription']



        return quiz_dict

    @classmethod
    def add_quiz_quizshelf(cls, user_id, quizshelf):
        # Todo: add unique together user_id, quiz_id
        quiz = QuizBank.objects(id=quizshelf.quizId).first()
        if not quiz or not quiz.published or quiz.deleted:
            raise DoesNotExist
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
