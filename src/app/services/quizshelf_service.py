from ..models.db_models import QuizShelf, QuizBank
from ..exceptions.service_exceptions import DoesNotExist, OperationNotPossible
from ..utils.logger import logger


class QuizShelfService:

    @classmethod
    def get_quizshelf(cls, user_id):
        quiz = QuizShelf.objects(userId=user_id).all()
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
            for q, question in enumerate(quiz_dict['quiz']['questions']):
                for o, option in enumerate(question['options']):
                    del quiz_dict['quiz']['questions'][q]['options'][o]['correctAnswer']
                del quiz_dict['quiz']['questions'][q]['answerDescription']

        return quiz_dict

    @classmethod
    def add_quiz_quizshelf(cls, user_id, quizshelf):
        # Todo: add unique together user_id, quiz_id
        quiz = QuizBank.objects(id=quizshelf.quizId).first()
        if not quiz or not quiz.published or quiz.deleted:
            raise DoesNotExist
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
    def delete_quiz_quizshelf(cls, user_id, quizshelf):

        quiz = QuizShelf.objects(userId=user_id, quiz__id=quizshelf.quizId).first()
        if not quiz or not quiz.published or quiz.deleted:
            raise DoesNotExist
        quiz.deleted = True

        return "Removed from Quiz Shelf!"
