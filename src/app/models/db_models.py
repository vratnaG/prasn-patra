from mongoengine import *
import json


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


class Quiz(DynamicDocument):
    code = StringField()
    language = ReferenceField(Language)
    logo = StringField(null=True)
    title = StringField()
    subtitle = StringField(null=True)

    def to_dict(self):
        dict_data = json.loads(self.to_json())
        del dict_data['_id']
        dict_data["language"] = self.language.name
        return dict_data


class QuizBank(Document):
    userId = StringField()
    quiz = ReferenceField(Quiz, dbref=True)
    published = BooleanField(default=False)
    expire = DateField(null=True)
    scheduledResult = DateField(null=True)
    deleted = BooleanField(default=False)

    def to_dict(self):
        return {
            "id": str(self.id),
            "code": str(self.quiz.code),
            "logo": self.quiz.logo,
            "title": self.quiz.title,
            "language": self.quiz.language.name,
            "published": self.published,
            "expire": self.expire,
            "scheduledResult": self.scheduledResult,

        }

    def to_long_dict(self):
        return {
            "id": str(self.id),
            "quiz": self.quiz.to_dict(),
            "published": self.published,
            "expire": self.expire,
            "scheduledResult": self.scheduledResult,

        }


class Result(DynamicDocument):
    quizBank = ReferenceField(QuizBank, dbref=True)


class QuizShelf(Document):
    userId = StringField()
    quiz = ReferenceField(QuizBank, dbref=True)
    completed = BooleanField()
    favourite = BooleanField()
    result = ReferenceField(Result, dbref=True)
    deleted = BooleanField(default=False)

    def to_dict(self):
        return {
            "id": str(self.id),
            "quizId": str(self.quiz.id),
            "code": str(self.quiz.quiz.code),
            "logo": self.quiz.quiz.logo,
            "language": self.quiz.quiz.language.name,
            "title": self.quiz.quiz.title,
            "completed": self.completed,
            "favourite": self.favourite,
        }


class Instructions(DynamicDocument):
    quiz = ReferenceField(QuizBank, dbref=True)