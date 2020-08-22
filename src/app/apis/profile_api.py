from fastapi import APIRouter
from starlette.responses import JSONResponse
from ..models.request_models import Profile
from ..services.profile_service import ProfileService
from ..exceptions.service_exceptions import AlreadyExist, InvalidQuizId, DoesNotExist


router = APIRouter()


@router.post("/user/{source_user_id}/profile")
async def add_user_profile(source_user_id, profile: Profile):
    try:
        return JSONResponse(status_code=201,
                            content=ProfileService.add_profile(source_user_id, profile))
    except DoesNotExist as e:
        return JSONResponse(status_code=204, content=str(e))

    except AlreadyExist:
        return JSONResponse(status_code=204, content="Can not create! Try to update")


@router.get("/user/{source_user_id}/profile")
async def add_user_profile(source_user_id):
    return JSONResponse(status_code=200,
                        content=ProfileService.get_profiles(source_user_id))


@router.put("/user/{source_user_id}/profile/{usr_id}")
async def update_user_profile(source_user_id, user_id, profile: Profile):
    try:
        return JSONResponse(status_code=200,
                            content=ProfileService.update_profile(source_user_id, user_id, profile))
    except DoesNotExist as e:
        return JSONResponse(status_code=204, content=str(e))

    except AlreadyExist:
        return JSONResponse(status_code=204, content="Can not create! Try to update")

