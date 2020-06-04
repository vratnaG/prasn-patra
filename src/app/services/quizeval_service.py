class QuizProcessor:
    def __init__(self, quiz):
        self.quiz = quiz
        self.eval_result = None

    def evaluate(self, answer):
        self.eval_result = 'processing ...'

    def result(self):
        return self.eval_result