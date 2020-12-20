from fastapi import APIRouter, Depends
from starlette.responses import JSONResponse
from ..models.request_models import Profile
from ..services.profile_service import ProfileService
from ..exceptions.service_exceptions import AlreadyExist, InvalidQuizId, DoesNotExist
# from src.app.authentication import validate_user
from src.app.auth.auth_service import user_authorize, user_authenticate

router = APIRouter()


@router.post("/user/{source_user_id}/profile/", dependencies=[Depends(user_authenticate)])
async def add_user_profile(source_user_id, profile: Profile):
    try:
        return JSONResponse(status_code=201,
                            content=ProfileService.add_profile(source_user_id, profile))
    except DoesNotExist as e:
        return JSONResponse(status_code=204, content=str(e))

    except AlreadyExist:
        return JSONResponse(status_code=204, content="Can not create! Try to update")


@router.get("/user/{source_user_id}/profile/", dependencies=[Depends(user_authenticate)])
async def get_user_profiles(source_user_id):
    return JSONResponse(status_code=200,
                        content=ProfileService.get_profiles(source_user_id))


@router.put("/user/{source_user_id}/profile/{user_id}/", dependencies=[Depends(user_authorize)])
async def update_user_profile(source_user_id, user_id, profile: Profile):
    try:
        return JSONResponse(status_code=200,
                            content=ProfileService.update_profile(source_user_id, user_id, profile))
    except DoesNotExist as e:
        return JSONResponse(status_code=204, content=str(e))

    except AlreadyExist:
        return JSONResponse(status_code=204, content="Can not create! Try to update")


@router.delete("/user/{source_user_id}/profile/{user_id}/", dependencies=[Depends(user_authorize)])
async def delete_user_profile(source_user_id, user_id):
    try:
        return JSONResponse(status_code=200,
                            content=ProfileService.delete_profile(source_user_id, user_id))
    except DoesNotExist as e:
        return JSONResponse(status_code=204, content=str(e))


