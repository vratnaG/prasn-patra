from mongoengine import connect
from .setting import MONGO_CONNECTION_STRING


def connect_mongodb():

    return connect(
        host=MONGO_CONNECTION_STRING,
        alias="default"
    )