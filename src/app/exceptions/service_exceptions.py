class AlreadyExist(Exception):
    pass


class InvalidQuizId(Exception):
    pass


class DoesNotExist(Exception):
    def __str__(self):
        return "No such item exist"


class OperationNotPossible(Exception):
    pass
