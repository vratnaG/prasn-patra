import json, datetime
from mongoengine import *
from .request_models import Language as PD_Language


class Language(Document):
    name = StringField()
    displayName = StringField()
    code = StringField(unique=True)

    def to_dict(self):
        return {
            "id": str(self.id),
            "code": self.code,
            "name": self.name,
            "displayName": self.displayName
        }

    def to_pydentic(self):

        return PD_Language(code=self.code,
                           name=self.name,
                           displayName=self.displayName)


class Quiz(DynamicDocument):
    code = StringField()
    language = ReferenceField(Language)
    logo = StringField(null=True)
    title = StringField()
    category = StringField(null=True)
    sections = ListField(DictField())
    protected = BooleanField()
    created = DateTimeField(default=datetime.datetime.utcnow())
    meta = {'indexes': [
        {'fields': ['$title', "$category"],
         'language_override': "dummy",
         'weights': {'title': 10, 'category': 2}
         }
    ]}

    def to_dict(self):
        dict_data = json.loads(self.to_json())
        del dict_data['_id']
        dict_data["language"] = self.language.name
        return dict_data


class QuizBank(Document):
    userId = StringField()
    published = BooleanField(default=False)
    expire = DateTimeField(null=True)
    scheduledResult = DateTimeField(null=True)
    deleted = BooleanField(default=False)
    created = DateTimeField(default=datetime.datetime.utcnow())

    def to_dict(self):
        return {
            "id": str(self.id),
            "code": str(self.quiz.code),
            "logo": self.quiz.logo,
            "title": self.quiz.title,
            "category": self.quiz.category,
            "language": self.quiz.language.name,
            "protected": self.quiz.protected,
            "published": self.published,
            "expire": self.expire.isoformat(),
            "scheduledResult": self.scheduledResult.isoformat(),

        }

    def overview(self):

        return {
            "id": str(self.id),
            "code": str(self.quiz.code),
            "logo": self.quiz.logo,
            "title": self.quiz.title,
            "category": self.quiz.category,
            "language": self.quiz.language.name,
            "protected": self.quiz.protected,
            "sections": len(self.quiz.sections),
            "sectionWiseQuestions": [len(sec["questions"]) for sec in list(self.quiz.sections)],
            "published": self.published,
            "expire": self.expire.isoformat(),
            "scheduledResult": self.scheduledResult.isoformat(),

        }

    def to_long_dict(self):
        return {
            "id": str(self.id),
            "quiz": self.quiz.to_dict(),
            "published": self.published,
            "expire": self.expire,
            "scheduledResult": self.scheduledResult,

        }


class QuizReport(DynamicDocument):
    userId = StringField()
    quizBank = ReferenceField(QuizBank, dbref=True)
    totalQuestion = IntField()
    totalMarks = FloatField()
    attempted = IntField()
    correct = IntField()
    report = DictField()
    created = DateTimeField(default=datetime.datetime.utcnow())


class QuizShelf(Document):
    userId = StringField()
    quiz = ReferenceField(QuizBank, dbref=True)
    completed = BooleanField()
    favourite = BooleanField()
    report = ReferenceField(QuizReport, null=True, dbref=True)
    deleted = BooleanField(default=False)
    created = DateTimeField(default=datetime.datetime.utcnow())

    def to_dict(self):
        return {
            "id": str(self.id),
            "quizId": str(self.quiz.id),
            "code": str(self.quiz.quiz.code),
            "logo": self.quiz.quiz.logo,
            "language": self.quiz.quiz.language.name,
            "title": self.quiz.quiz.title,
            "category": self.quiz.quiz.category,
            "completed": self.completed,
            "favourite": self.favourite,
        }


class Instruction(DynamicDocument):
    quiz = ReferenceField(QuizBank, dbref=True)
    instructions = DictField()
    created = DateTimeField(default=datetime.datetime.utcnow())

    def to_dict(self):
        return self.instructions


class Tags(Document):
    quiz = ReferenceField(QuizBank, dbref=True)
    tags = ListField(StringField())
    created = DateTimeField(default=datetime.datetime.utcnow())

    def to_dict(self):
        return {
            "tags": self.tags
        }


class Reports(DynamicDocument):
    userId = StringField()
    quiz = ReferenceField(QuizBank, dbref=True)
    results = StringField()

    def results_str(self):
        return self.results


class UserProfile(Document):
    sourceUserId = StringField()
    name = StringField()
    gender = StringField()
    avatarUrl = StringField()
    relation = StringField()
    dob = DateTimeField()
    deleted = BooleanField(default=False)
    created = DateTimeField(default=datetime.datetime.utcnow())
    meta = {
        'indexes': [
            {'fields': ('sourceUserId', 'name', 'relation'), 'unique': True}
        ]
    }

    def to_dict(self):
        return {
            "userId": str(self.id),
            "sourceUserId": self.sourceUserId,
            "name": self.name,
            "gender": self.gender,
            "relation": self.relation,
            "avatarUrl": self.avatarUrl
        }


class QuizInfo(Document):
    userId = StringField()
    quiz = StringField()
    published = BooleanField(default=False)
    expire = DateTimeField(null=True)
    scheduledResult = DateTimeField(null=True)
    deleted = BooleanField(default=False)
    created = DateTimeField(default=datetime.datetime.utcnow())