from src.app.services.tags_service import TagsService
from src.app.services.quizbank_service import QuizBankService
from src.app.services.instruct_service import InstructionService
from src.app.services.quizeval_service import QuizProcessor
from src.app.services.profile_service import ProfileService
from src.app.utils.utils import mocs_file_json
from src.app.models.request_models import Tag, QuizBank, Instruction, Attachment, Profile
from src.app.utils.logger import logger

class Store:
    def __init__(self):
        self.USER_ID = "anand.ratna"
        self.QUIZ_ID = None
        self.TAGS = ['Maths', 'phy']
        self.INSTRUCTIONS = {"text": "Do this", "attachments": []}
        # self.QUIZ_ANS = mocs_file_json('')


store = Store()


def test_create_quiz():
    quiz = QuizBank(**mocs_file_json('new_quiz'))
    result = QuizBankService.create_quiz(store.USER_ID, quiz)
    store.QUIZ_ID = result['id']
    assert quiz.quiz.title == result['title']


def test_create_instr():
    inst = Instruction(**store.INSTRUCTIONS)
    InstructionService.create_instruction_to_quiz(store.USER_ID, store.QUIZ_ID, inst)


def test_get_instr():

    inst = InstructionService.get_instruction_from_quiz(store.QUIZ_ID)

    assert inst["text"] == store.INSTRUCTIONS["text"]


def test_update_instr():

    inst = Instruction(**store.INSTRUCTIONS)
    inst.attachments = [Attachment(type="image", data="http://picsum.photos/300", caption="img-1")]
    InstructionService.update_instruction_to_quiz(store.USER_ID, store.QUIZ_ID, inst)

    res_tag = InstructionService.get_instruction_from_quiz(store.QUIZ_ID)

    assert res_tag == dict(inst)


def test_create_tag():
    tag = Tag(tags=store.TAGS)
    TagsService.create_tags_to_quiz(store.USER_ID, store.QUIZ_ID, tag)


def test_get_tag():

    tag = TagsService.get_tags_from_quiz(store.QUIZ_ID)

    assert tag['tags'] == store.TAGS


def test_update_tag():

    tag = Tag(tags=(store.TAGS+['text']))

    TagsService.update_tags_to_quiz(store.USER_ID, store.QUIZ_ID, tag)

    res_tag = TagsService.get_tags_from_quiz(store.QUIZ_ID)

    assert res_tag['tags'] == tag.tags

# def test_evaluate(quiz_id):
#     response = QuizProcessor(quiz_id, store
#     pass


def test_add_profile():
    profile = Profile(name='vikas-1', relation='brother', gender='male')
    try:
        result = ProfileService.add_profile(source_user_id=store.USER_ID, user=profile)
    except:
        print("failed")


def test_get_profiles():
    result = ProfileService.get_profiles(source_user_id=store.USER_ID)
    assert len(result) == 2


def test_update_profile():
    new_name = "lungad"
    result = ProfileService.get_profiles(source_user_id=store.USER_ID)
    user_id = result[0]["userId"]
    profile = Profile(name=new_name, relation='brother', gender='male')
    ProfileService.update_profile(source_user_id=store.USER_ID, user_id=user_id,user=profile)
    result = ProfileService.get_profiles(source_user_id=store.USER_ID)
    assert new_name == result[0]["name"]