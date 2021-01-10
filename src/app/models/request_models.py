from typing import Dict, FrozenSet, List, Optional, Sequence, Set, Tuple, Union
from enum import Enum, IntEnum
from pydantic import BaseModel, ValidationError, validator, root_validator
from datetime import datetime, timedelta


class QuizType(str, Enum):
    quiz = 'quiz'
    form = 'form'


class QuestionType(str, Enum):
    single_select_mcq = 'single-select-mcq'
    multi_select_mcq = 'multi-select-mcq'
    date = 'date'
    input_number = 'input-number'
    input_text = 'input-text'


class DataType(str, Enum):
    image = 'image'
    text = 'text'
    video = 'video'
    md_tex = 'md_katex'


class UpdatePolicy(str, Enum):
    eval_taken = 'eval-taken'
    reset_taken = 'reset-taken'
    no_change = 'no-change'


class Relation(str, Enum):
    self = 'self'
    son = 'son'
    daughter = 'daughter'
    father = 'father'
    mother = 'mother'
    brother = 'brother'
    sister = 'sister'
    parent = 'parent'
    other = 'other'


class Gender(str, Enum):
    male = 'male'
    female = 'female'
    other = 'other'


class EvaluationScheme(BaseModel):
    negMarkFraction: float = 0
    partialScore: bool = False
    maxScore: float = 1
    maxTimeSec: int = 0


class Attachment(BaseModel):
    type: DataType
    data: str
    caption: str = None


class DescriptionBody(BaseModel):
    text: str = None
    attachments: List[Attachment]


class Option(BaseModel):
    id: int
    optionDescription: DescriptionBody
    correctAnswer: str = None
    optionSpeech: str = None


class Question(BaseModel):
    id: int
    type: QuestionType
    questionSpeech: str = None
    questionDescription: DescriptionBody
    options: List[Option]
    answerDescription: DescriptionBody
    evaluationScheme: EvaluationScheme
    @validator('options')
    def option_description_not_none(cls, v, values, **kwargs):
        for i, x in enumerate(v):
            if not x.optionDescription.text \
                    and not x.optionDescription.attachments \
                    and values['type'] not in ['input-text', 'input-number', 'date']:
                raise ValueError('option[{}] text or attachment is required'.format(i))
        return v


class Section(BaseModel):
    id: int
    description: DescriptionBody
    questions: List[Question]


# class Quiz(BaseModel):
#     code: str = None
#     language: str
#     logo: str = None
#     title: str
#     subtitle: str = None
#     type: QuizType
#     maxTimeSec: int = 0
#     protected: Optional[str]
#     shuffle: bool = False
#     autoEvaluate: bool = False
#     questions: List[Question]

class PrasnPatra(BaseModel):
    code: str = None
    language: str
    logo: str = "http://picsum.photos/150"

    title: str
    category: str = None

    tags: List[str]
    instructions: DescriptionBody

    type: QuizType
    maxTimeSec: int = 0
    protected: bool = False
    shuffle: bool = False
    autoEvaluate: bool = False

    sections: List[Section]
    expire: datetime = datetime.utcnow() + timedelta(days=5 * 365)
    scheduledResult: datetime = datetime.utcnow()

    @validator('title')
    def cant_empty(cls, v):
        if not v.strip():
            raise ValueError("required field cant be empty")
        return v.strip()


class PrasnPatraSettings(BaseModel):
    userId: str
    published: bool = False
    deleted: bool = False
    createdAt: datetime = datetime.utcnow()
    updatedAt: datetime = datetime.utcnow()


class Quiz(BaseModel):
    code: str = None
    language: str
    logo: str = "http://picsum.photos/150"
    title: str
    category: str = None
    type: QuizType
    maxTimeSec: int = 0
    protected: bool = False
    shuffle: bool = False
    autoEvaluate: bool = False
    sections: List[Section]


class QuizBank(BaseModel):
    quiz: Quiz
    published: bool = False
    expire: datetime = None
    scheduledResult: datetime = None


class UpdateQuiz(BaseModel):
    updatePolicy: UpdatePolicy
    quiz: Quiz


class Answer(BaseModel):
    questionId: int
    selectedOptions: List[Union[int, str]]


class AnswerSheet(BaseModel):
    pass


class Instruction(DescriptionBody):
    pass


class PrasnPatraShelf(BaseModel):
    ppId: str
    favourite: bool = False
    deleted: bool = False


class QuizShelf(BaseModel):
    quizId: str
    favourite: bool = False
    deleted: bool = False


class Tag(BaseModel):
    tags: List[str]


class Language(BaseModel):
    code: str
    name: str
    displayName: str


class Profile(BaseModel):
    name: str
    avatarUrl: str = "http://picsum.photos/100"
    gender: Optional[Gender]
    dob: datetime = None
    relation: Relation

class CandidateResponse(BaseModel):
    sessionId: str
    startedAt: datetime
    response: dict


class UserId(BaseModel):
    userId: str