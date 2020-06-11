from fastapi import APIRouter
from starlette.responses import JSONResponse
from ..models.request_models import Tag
from ..services.tags_service import TagsService
from ..exceptions.service_exceptions import AlreadyExist, InvalidQuizId, DoesNotExist


router = APIRouter()

# TODO: Quiz Tags API


@router.post("/user/{user_id}/quizbank/{quiz_id}/tags")
async def create_tag_to_quiz(user_id, quiz_id, tag: Tag):
    try:
        return JSONResponse(status_code=201,
                            content=TagsService.create_tags_to_quiz(user_id,
                                                                    quiz_id,
                                                                    tag))
    except DoesNotExist as e:
        return JSONResponse(status_code=204, content=str(e))

    except AlreadyExist:
        return JSONResponse(status_code=204, content="Can not create! Try to update")


@router.put("/user/{user_id}/quizbank/{quiz_id}/tags")
async def update_tag_to_quiz(user_id, quiz_id, tag:Tag):
    try:
        _ = user_id
        return TagsService.update_tags_to_quiz(user_id, quiz_id, tag)
    except DoesNotExist as e:
        return JSONResponse(status_code=204, content=str(e))


@router.get("/user/{user_id}/quizbank/{quiz_id}/tags")
async def get_tag_from_quiz(user_id, quiz_id):
    try:
        _ = user_id
        return TagsService.get_tags_from_quiz(quiz_id)
    except DoesNotExist as e:
        return JSONResponse(status_code=204, content=str(e))