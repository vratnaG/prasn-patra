class AlreadyExist(Exception):
    def __str__(self):
        return "Item already exist"


class InvalidQuizId(Exception):
    pass


class DoesNotExist(Exception):
    def __str__(self):
        return "No such item exist"


class OperationNotPossible(Exception):
    pass


class InvalidKey(Exception):
    def __str__(self):
        return "Invalid Key"

class ResultNotAvailable(Exception):
    pass