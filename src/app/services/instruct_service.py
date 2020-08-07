from ..models.db_models import Instruction, QuizBank
from ..exceptions.service_exceptions import AlreadyExist, DoesNotExist


class InstructionService:

    @classmethod
    def create_instruction_to_quiz(cls, user_id, quiz_id, instr_data):

        quiz = QuizBank.objects(userId=user_id, id=quiz_id).first()

        if not quiz:
            raise DoesNotExist

        if Instruction.objects(quiz=quiz).first():
            raise AlreadyExist

        Instruction(quiz=quiz, instructions=instr_data.dict()).save()

        return "Instruction associated with quiz"

    @classmethod
    def get_instruction_from_quiz(cls, quiz_id):
        quiz = QuizBank.objects(id=quiz_id).first()
        if not quiz:
            raise DoesNotExist

        instruction = Instruction.objects(quiz=quiz).first()
        if not instruction:
            raise DoesNotExist

        return instruction.to_dict()

    @classmethod
    def update_instruction_to_quiz(cls, user_id, quiz_id, instr_data):

        quiz = QuizBank.objects(userId=user_id, id=quiz_id).first()
        if not quiz:
            raise DoesNotExist

        instruction = Instruction.objects(quiz=quiz).first()
        if not instruction:
            # raise DoesNotExist
            instruction = Instruction(quiz=quiz, instructions=instr_data.dict()).save()
            return instruction.to_dict()

        instruction.update(instructions=instr_data.dict())

        return instruction.to_dict()