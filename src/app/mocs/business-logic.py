quiz = {}


def validate_QAType(Ques):

    if Ques.QAType == 'single-select':
        corrrtFound = False
        for opt in Ques.answer.options:
            if opt.correctAnswer == True:
                if corrrtFound:
                    return False
                corrrtFound = True
        return corrrtFound

    if Ques.QAType == 'multiple-select':
        corrrtFound = False
        for opt in Ques.answer.options:
            if opt.correctAnswer == True:
                corrrtFound = True
        return corrrtFound