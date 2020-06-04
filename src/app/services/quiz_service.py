from ..models.db_models import QuizBank, Quiz, Language, Result
from uuid import uuid4
from ..exceptions.service_exceptions import AlreadyExist, InvalidQuizId, DoesNotExist
from ..exceptions.service_exceptions import OperationNotPossible
from ..utils.mongo_utils import convert_dict_to_update

class QuizProcessor:
    def __init__(self, quiz):
        self.quiz = quiz
        self.eval_result = None

    def evaluate(self, answer):
        self.eval_result = 'processing ...'
        pass

    def result(self):
        return self.eval_result


class PrasnPatra:

    @classmethod
    def create_quiz(cls, user_id, quiz_bank):

        #TODO: apply validation if quiz in diffrent language must have same no of qustions and options

        quiz_bank_dict = quiz_bank.dict()
        lang = Language.objects().get(name=quiz_bank.quiz.language)
        quiz_bank_dict['quiz']['language'] = lang
        code = quiz_bank_dict['quiz']["code"]
        if code and Quiz.objects(code=code, language=lang):
            raise AlreadyExist
        if code and not Quiz.objects(code=code).first():
            raise InvalidQuizId

        if not code:
            quiz_bank_dict['quiz']["code"] = str(uuid4())

        quiz = QuizBank(
                userId=user_id,
                quiz=Quiz(**quiz_bank_dict['quiz']).save(),
                published=quiz_bank_dict['published'],
                expire=quiz_bank_dict['expire'],
                scheduledResult=quiz_bank_dict['scheduledResult']
                ).save()

        return quiz.to_dict()

    @classmethod
    def update_quiz(cls, user_id, quiz_id, quiz_bank):
        """
        Update is allowed only if quiz is not attempted by anyone
        :param userId:
        :param quiz_id:
        :param quiz_bank:
        :return:
        """
        # Todo: Quiz can be updated valid update policy like reset attempted, date-validation,
        # Todo: If question are deleted or added in any of language other language quiz will also update
        # Todo: verify valid dates shlould be future dates result announcement/expiry must be grater than publish

        quiz = QuizBank.objects.get(userId=user_id, id=quiz_id)
        if not quiz or quiz.deleted:
            raise DoesNotExist

        if Result.objects(quizBank=quiz_id):
            raise OperationNotPossible

        quiz_bank_dict = quiz_bank.dict()
        lang = Language.objects().get(name=quiz_bank.quiz.language)
        quiz_bank_dict['quiz']['language'] = lang
        code = quiz_bank_dict['quiz']["code"]

        if code and not Quiz.objects(code=code).first():
            raise InvalidQuizId
        quiz.quiz.delete()
        quiz.quiz = Quiz(**quiz_bank_dict['quiz']).save()
        quiz.update(
            published=quiz_bank_dict['published'],
            expire=quiz_bank_dict['expire'],
            scheduledResult=quiz_bank_dict['scheduledResult']
        )

        return quiz.to_dict()

    @classmethod
    def get_quizbank(cls, user_id):
        quizes = QuizBank.objects(userId=user_id, deleted=False).all()
        response = []
        for quiz in quizes:
            response.append(quiz.to_dict())
        return response

    @classmethod
    def get_quiz_quizbank(cls, user_id, quiz_id):
        quiz = QuizBank.objects.get(userId=user_id, id=quiz_id)
        return quiz.to_long_dict()

    @classmethod
    def delete_quiz_quizbank(cls, user_id, quiz_id):
        quiz = QuizBank.objects.get(userId=user_id, id=quiz_id)
        if not quiz:
            raise DoesNotExist
        quiz.update(deleted=True)
        return "Quiz deleted"