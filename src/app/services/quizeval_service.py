from ..models.db_models import QuizBank, QuizShelf, Reports
from ..utils.logger import logger
from ..models.request_models import Quiz
from ..models.response_models import QuestionStat
import datetime
import json

class QuizProcessor:
    def __init__(self, quiz_id, answers):
        self.type_input = ['input-number', 'input-text', 'date']
        self.type_mcq = ['single-select-mcq', 'multi-select-mcq']
        self.quiz_id = quiz_id
        self.quiz = Quiz(**QuizBank.objects().get(id=quiz_id).quiz.to_dict())
        self.answers_sheet = {}
        self.report = {}
        self.get_answer_sheet()
        self.answers = answers
        logger.error(self.answers)

        def correct_answers(options):
            ans = []
            for option in options:
                if option.correctAnswer == 'yes':
                    ans.append(option.id)
            return ans

        for section in self.quiz.sections:

            for ques in section.questions:

                self.report[str(ques.id)] = QuestionStat(maxScore=ques.evaluationScheme.maxScore)

                if ques.type in self.type_input:
                    self.answers_sheet[ques.id] = [ques.options[0].correctAnswer]

                if ques.type in self.type_mcq:
                    self.answers_sheet[ques.id] = correct_answers(ques.options)
            logger.info(self.answers_sheet)

    def get_answer_sheet(self):
        return self.answers_sheet

    def get_report(self, user_id):
        reports = Reports.objects(userId=user_id, quiz=self.quiz_id).first()
        if reports:
            results = reports.results_str()
            results = json.loads(results)
            # logger.warning(result["questionWise"])
            # result["datetime"] = result["datetime"].isoformat()
            return results
        return {"Error": "Error"}

    def eval_quiz(self, user_id):
        total_score = 0
        attempted = 0
        correct = 0
        partial_correct = 0
        total_max_score = 0
        for section in self.quiz.sections:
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
            "datetime": datetime.datetime.now().isoformat(),
            "totalScore": total_score,
            "totalMaxScore": total_max_score,
            "totalQuestion": len(self.answers_sheet),
            "correct": correct,
            "partialCorrect": partial_correct,
            "attempted": attempted,
            "unAttempted": len(self.answers_sheet)-attempted,
            "questionWise": self.report
        }
        QuizShelf.objects().get(quiz=QuizBank.objects().get(id=self.quiz_id), userId=user_id).update(completed=True)
        reports = Reports.objects(userId=user_id, quiz=QuizBank.objects().get(id=self.quiz_id)).first()
        if reports:
            results = json.loads(reports.results_str())
            results.append(result)
            reports.update(results=json.dumps(results))
        else:
            Reports(quiz=QuizBank.objects().get(id=self.quiz_id), userId=user_id, results=json.dumps([result])).save()

        # result["datetime"] = result["datetime"].isoformat()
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
