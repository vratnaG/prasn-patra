from mongoengine import connect
from .setting import MONGO_CONNECTION_STRING
from pymongo import MongoClient
import gridfs


def connect_mongodb():

    return connect(
        host=MONGO_CONNECTION_STRING,
        alias="default"
    )


def connect_pymongo():

    return MongoClient(host=MONGO_CONNECTION_STRING).prasnpatra


def connect_fs():
    db = MongoClient(host=MONGO_CONNECTION_STRING).prasn_patra_gridfs
    fs = gridfs.GridFS(db)
    return fs


fs = connect_fs()
db = connect_pymongo()

# db["prasn_patra"].create_index([('createdAt', -1)], name='sort')