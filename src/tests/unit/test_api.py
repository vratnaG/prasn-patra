import json

store = {}

def mocs_file_json(filename):
    f = open('src/app/mocs/'+filename+'.json')
    quiz = json.loads(f.read())
    f.close()
    return quiz

def test_ping(test_client):
    response = test_client.get('/')
    assert 200 == response.status_code

def test_language(test_client):
    response = test_client.get('/language')
    assert 200 == response.status_code

def test_create_new_quiz(test_client):

    quiz = mocs_file_json('new_quiz')
    response = test_client.post(url='/prasn-patra/user/2333222/quizbank', json=quiz)
    assert response.status_code == 201
    store['quiz'] = quiz
    store['code'] = response.json()['code']

def test_create_new_quiz_diffrent_lang(test_client):
    quiz = store['quiz']
    quiz['quiz']['language'] = 'Hindi'
    quiz['code'] = store['code']

    response = test_client.post(url='/prasn-patra/user/2333222/quizbank', json=quiz)
    assert response.status_code == 201
    store['id'] = response.json()['id']

def test_get_created_quiz(test_client):
    response = test_client.get(url='/prasn-patra/user/2333222/quizbank/'+store['id'])
    assert response.status_code == 200
    store['quiz'] = response.json()

def test_duplicate_quiz(test_client):
    response = test_client.post(url='/prasn-patra/user/2333222/quizbank', json=store['quiz'])
    print(response.json())
    assert response.status_code == 409

def test_created_quiz_invalid_quizid(test_client):
    quiz = store['quiz']
    quiz['quiz']['code'] = '121232112233'
    response = test_client.post(url='/prasn-patra/user/2333222/quizbank', json=quiz)
    assert response.status_code == 409

def test_delete_quiz(test_client):

    response = test_client.delete(url='/prasn-patra/user/2333222/quizbank/'+store['id'])
    assert response.status_code == 200

def test_delete_quiz1(test_client):

    response = test_client.delete(url='/prasn-patra/user/2333222/quizbank/1e2e2e123e21')
    assert response.status_code == 400

# def test_add_quiz_quizbank():
#     response = test_client.post(url='/prasn-patra/user/2333222/quizbank/1e2e2e123e21'
#                                 json={})
#     assert response.status_code == 400
