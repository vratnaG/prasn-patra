from fastapi import APIRouter
from starlette.responses import JSONResponse
from ..models.request_models import Instruction
from ..exceptions.service_exceptions import AlreadyExist, InvalidQuizId, DoesNotExist
from ..services.instruct_service import InstructionService

router = APIRouter()


# TODO: Instructions API
@router.post("/user/{user_id}/quizbank/{quiz_id}/instructions")
async def create_instr_to_quiz(user_id, quiz_id, instr: Instruction):
    try:
        return JSONResponse(status_code=201,
                            content=InstructionService.create_instruction_to_quiz(user_id,
                                                                                  quiz_id,
                                                                                  instr))
    except DoesNotExist as e:
        return JSONResponse(status_code=204, content=str(e))

    except AlreadyExist:
        return JSONResponse(status_code=204, content="Can not create! Try to update")


@router.put("/user/{user_id}/quizbank/{quiz_id}/instructions")
async def update_tag_to_quiz(user_id, quiz_id, instr:Instruction):
    try:
        _ = user_id
        return InstructionService.update_instruction_to_quiz(user_id, quiz_id, instr)
    except DoesNotExist as e:
        return JSONResponse(status_code=204, content=str(e))


@router.get("/user/{user_id}/quizbank/{quiz_id}/instructions")
async def get_tag_from_quiz(user_id, quiz_id):
    try:
        _ = user_id
        return InstructionService.get_instruction_from_quiz(quiz_id)
    except DoesNotExist as e:
        return JSONResponse(status_code=204, content=str(e))
