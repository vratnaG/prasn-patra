from pydantic import BaseModel, ValidationError, validator, root_validator


class QuestionStat(BaseModel):
    attempted: bool = False
    score: float = None
    maxScore: float = None

