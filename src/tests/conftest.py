from pytest import fixture
from starlette.testclient import TestClient

@fixture(scope='session')
def test_client():
    from src.app.server import app
    with TestClient(app) as test_client:
        yield test_client