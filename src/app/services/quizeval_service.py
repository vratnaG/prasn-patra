from ..models.db_models import QuizBank, QuizShelf, Reports
from ..utils.logger import logger
from ..models.request_models import PrasnPatra, CandidateResponse
from ..models.response_models import QuestionStat
import datetime
import json
from src.app.connections import db
from bson import ObjectId
from src.app.utils.mongo_utils import refactor_object_id
from ..exceptions.service_exceptions import ResultNotAvailable, DoesNotExist


pp_bank = "prasn_patra"
pp_reports = "pp_paaridanm"
pp_shelf = "pp_sangrah"
pp_session = "pp_session"

class QuizProcessor:
    def __init__(self, pp_id, candidate_response):
        self.type_input = ['input-number', 'input-text', 'date']
        self.type_mcq = ['single-select-mcq', 'multi-select-mcq']
        self.pp_id = ObjectId(pp_id)
        self.prasn_patra = None
        self.answers_sheet = {}
        self.report = {}
        self.candidate_response = candidate_response.dict()
        self.answers = candidate_response.response
        logger.error(self.answers)
        prasn_patra = db[pp_bank].find_one({'_id': ObjectId(pp_id)})
        print(prasn_patra)
        self.prasn_patra = PrasnPatra(**prasn_patra)

        def correct_answers(options):
            ans = []
            for option in options:
                if option.correctAnswer == 'yes':
                    ans.append(option.id)
            return ans

        for section in self.prasn_patra.sections:

            for ques in section.questions:

                self.report[str(ques.id)] = QuestionStat(maxScore=ques.evaluationScheme.maxScore)

                if ques.type in self.type_input:
                    self.answers_sheet[ques.id] = [ques.options[0].correctAnswer]

                if ques.type in self.type_mcq:
                    self.answers_sheet[ques.id] = correct_answers(ques.options)
            logger.info(self.answers_sheet)

    def get_answer_sheet(self):
        return self.answers_sheet

    @classmethod
    def get_report(self, pp_id, user_id):

        look_up = {"_id": ObjectId(pp_id)}
        pp = db[pp_bank].find_one(look_up)

        if pp:
            if pp["scheduledResult"] > datetime.datetime.utcnow():
                raise ResultNotAvailable(pp["scheduledResult"].isoformat())

        look_up = {"userId": user_id, "ppId": pp_id, "completed": True}
        reports = db[pp_session].find(look_up, {"report": 1})
        reports = [doc["report"] for doc in reports]
        return reports

    @classmethod
    def get_report_for_source(self, source_user, pp_id, user_id):

        look_up = {"_id": ObjectId(pp_id), "userId": source_user}
        pp = db[pp_bank].find_one(look_up)

        if not pp:
            raise DoesNotExist

        look_up = {"userId": user_id, "ppId": pp_id, "completed": True}
        reports = db[pp_session].find(look_up, {"report": 1, "_id": 1})
        response = []
        for doc in reports:
            report = doc["report"]
            report["sessionId"] = str(doc["_id"])
            response.append(report)
        return response

    def eval_quiz(self, user_id):
        total_score = 0
        attempted = 0
        correct = 0
        partial_correct = 0
        total_max_score = 0
        for section in self.prasn_patra.sections:
            for ques in section.questions:
                ans = self.answers.get(str(ques.id), None)
                total_max_score += ques.evaluationScheme.maxScore
                if ans:

                    score = 0
                    if ques.type in self.type_input:
                        score = self.eval_single_type(ques, ans)
                        total_score += score
                    elif ques.type == 'single-select-mcq':
                        score = self.eval_single_type(ques, ans)
                        total_score += score
                    elif ques.type == 'multi-select-mcq':
                        score = self.eval_multi_mcq_type(ques, ans)
                        total_score += score

                    attempted += 1
                    if score > 0:
                        if ques.evaluationScheme.partialScore and not score == ques.evaluationScheme.maxScore:
                            partial_correct += 1
                        else:
                            correct += 1

                    self.report[str(ques.id)].attempted = True
                    self.report[str(ques.id)].score = score
        for k in self.report:
            self.report[k] = self.report[k].dict()
        result = {
            "finishedAt": datetime.datetime.utcnow().isoformat(),
            "totalScore": total_score,
            "totalMaxScore": total_max_score,
            "totalQuestion": len(self.answers_sheet),
            "correct": correct,
            "partialCorrect": partial_correct,
            "attempted": attempted,
            "unAttempted": len(self.answers_sheet)-attempted,
            "questionWise": self.report,
            "userResponse": self.answers
        }
        look_up = {"userId": user_id, "ppId": self.pp_id}
        values = {"$set": {"completed": True}}
        _ = db[pp_shelf].update_one(look_up, values)

        # values = {"$push": {"reports": result}}
        # db[pp_reports].update_one(look_up, values, upsert=True)
        
        look_up = {"_id": ObjectId(self.candidate_response["sessionId"]), "userId": user_id, "ppId": str(self.pp_id), "completed": False}
        values = {"$set": {"startedAt": self.candidate_response["startedAt"], "completed": True, "report": result}}
        print(look_up)
        r = db[pp_session].update_one(look_up, values)
        print(r)
        return result

    def eval_single_type(self, question, answer):

        if self.answers_sheet[question.id] == answer:
            return question.evaluationScheme.maxScore

        if question.evaluationScheme != 0:
            return - (question.evaluationScheme.maxScore * question.evaluationScheme.negMarkFraction)
        return 0

    def eval_multi_mcq_type(self, question, answer):

        if self.answers_sheet[question.id] == answer:
            return question.evaluationScheme.maxScore

        if question.evaluationScheme.partialScore:
            if set(answer) <= set(self.answers_sheet[question.id]):
                total = len(self.answers_sheet[question.id])
                correct_fraction = len(answer)
                return (correct_fraction*question.evaluationScheme.maxScore)/total

        if question.evaluationScheme != 0:
            return - (question.evaluationScheme.maxScore * question.evaluationScheme.negMarkFraction)
        return 0
