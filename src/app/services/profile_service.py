from ..models.db_models import UserProfile
from ..exceptions.service_exceptions import AlreadyExist, DoesNotExist


class ProfileService:

    @classmethod
    def add_profile(cls, source_user_id, user):
        user_doc = user.dict()
        user_doc['sourceUserId'] = source_user_id
        try:
            user = UserProfile(**user_doc).save()
            return user.to_dict()
        except Exception as e:
            print(e)
            raise Exception(str(e))

    @classmethod
    def update_profile(cls, source_user_id, user_id, user):

        user_profile = UserProfile.objects(sourceUserId=source_user_id, id=user_id).first()
        if not user_profile:
            raise DoesNotExist

        user_doc = user.dict()
        if 'userId' in user_doc:
            del user_doc['userId']

        user_profile.update(**user_doc)

        return user_profile.to_dict()

    @classmethod
    def get_profiles(cls, source_user_id):

        profiles = UserProfile.objects(sourceUserId=source_user_id, deleted=False).all()

        profiles_list = []

        for profile in profiles:
            profiles_list.append(profile.to_dict())

        return profiles_list

    @classmethod
    def delete_profile(cls, source_user_id, user_id):

        profile = UserProfile.objects(sourceUserId=source_user_id, id=user_id).first()

        if not profile:
            raise DoesNotExist
        profile.update(deleted=True)

        return {"message": "profile is disabled"}

