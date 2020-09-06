from ..models.db_models import QuizBank, Quiz, Language, QuizReport
from uuid import uuid4
from ..exceptions.service_exceptions import AlreadyExist, InvalidQuizId, DoesNotExist
from ..exceptions.service_exceptions import OperationNotPossible
from src.app.authentication import generate_key


class QuizBankService:

    @classmethod
    def create_quiz(cls, user_id, quiz_bank):

        #TODO: apply validation if quiz in diffrent language must have same no of qustions and options
        quiz_bank = cls.refactor_question_ids(quiz_bank)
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
        response = quiz.to_dict()

        return response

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
        quiz_bank = cls.refactor_question_ids(quiz_bank)
        quiz = QuizBank.objects.get(userId=user_id, id=quiz_id)
        if not quiz or quiz.deleted:
            raise DoesNotExist

        # Quiz is already taken
        if QuizReport.objects(quizBank=quiz_id):
            raise OperationNotPossible

        quiz_bank_dict = quiz_bank.dict()
        lang = Language.objects().get(name=quiz_bank.quiz.language)
        quiz_bank_dict['quiz']['language'] = {
            "$ref": "language",
            "$id": lang.id
        }
        code = quiz_bank_dict['quiz']["code"]

        if code and not Quiz.objects(code=code).first():
            raise InvalidQuizId

        quiz.quiz.update(__raw__={'$set': quiz_bank_dict['quiz']})

        quiz.update(
            published=quiz_bank_dict['published'],
            expire=quiz_bank_dict['expire'],
            scheduledResult=quiz_bank_dict['scheduledResult']
        )
        # quiz.quiz = Quiz(**quiz_bank_dict['quiz']).save()
        # quiz.save()
        quiz = QuizBank.objects.get(userId=user_id, id=quiz_id)

        return quiz.to_dict()

    @classmethod
    def get_quizbank(cls, user_id, offset=0, limit=20):
        quizes = QuizBank.objects(userId=user_id, deleted=False).skip(offset).limit(limit)
        response = []
        for quiz in quizes:
            response.append(quiz.to_dict())
        return response

    @classmethod
    def get_quiz_quizbank(cls, user_id, quiz_id):
        quiz = QuizBank.objects.get(userId=user_id, id=quiz_id)
        return quiz.to_long_dict()

    @classmethod
    def get_key_quiz_quizbank(cls, user_id, quiz_id):
        quiz = QuizBank.objects.get(userId=user_id, id=quiz_id)

        return {"key": generate_key(quiz.to_dict()["title"].encode('utf-8'))}

    @classmethod
    def delete_quiz_quizbank(cls, user_id, quiz_id):
        quiz = QuizBank.objects.get(userId=user_id, id=quiz_id)
        if not quiz:
            raise DoesNotExist
        quiz.update(deleted=True)
        return "Removed from Quiz Bank!"

    @classmethod
    def refactor_question_ids(cls, quiz):
        qid = 0
        for s, section in enumerate(quiz.quiz.sections):
            section.id = s+1

            for q, ques in enumerate(section.questions):
                qid += 1
                ques.id = str(qid)

                for o, option in enumerate(ques.options):

                    option.id = o+1
        return quiz

    @classmethod
    def summary(cls, user_id):
        total = QuizBank.objects(userId=user_id, deleted=False).count()
        quiz_count = QuizBank.objects(userId=user_id, deleted=False, published=True).count()
        return {"published": quiz_count, "total": total}