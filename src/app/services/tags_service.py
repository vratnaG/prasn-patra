from ..models.db_models import Tags, QuizBank
from ..exceptions.service_exceptions import AlreadyExist, DoesNotExist


class TagsService:

    @classmethod
    def create_tags_to_quiz(cls, user_id, quiz_id, tag_data):

        quiz = QuizBank.objects(userId=user_id, id=quiz_id).first()

        if not quiz:
            raise DoesNotExist

        if Tags.objects(quiz=quiz).first():
            raise AlreadyExist

        Tags(quiz=quiz, tags=tag_data.tags).save()

        return "Tags associated with quiz"

    @classmethod
    def get_tags_from_quiz(cls, quiz_id):
        quiz = QuizBank.objects(id=quiz_id).first()
        if not quiz:
            raise DoesNotExist

        tag = Tags.objects(quiz=quiz).first()
        if not tag:
            raise DoesNotExist

        return tag.to_dict()

    @classmethod
    def update_tags_to_quiz(cls, user_id, quiz_id, tag_data):

        quiz = QuizBank.objects(userId=user_id, id=quiz_id).first()
        if not quiz:
            raise DoesNotExist

        tags = Tags.objects(quiz=quiz).first()
        if not tags:
            tags = Tags(quiz=quiz, tags=tag_data.tags).save()
            return tags.to_dict()
            # raise DoesNotExist

        tags.update(tags=tag_data.tags)

        return tags.to_dict()