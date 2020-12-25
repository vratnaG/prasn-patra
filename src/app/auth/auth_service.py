from datetime import datetime, timedelta
from typing import Optional
from google.oauth2 import id_token
from google.auth.transport import requests
from fastapi import Depends, APIRouter, HTTPException, status, Request
from fastapi_jwt_auth import AuthJWT
from pydantic import BaseModel
from ..connections import db
from ..models.db_models import UserProfile
from src.app.utils.logger import logger

# to get a string like this run:
# openssl rand -hex 32
db["token_blacklist"].create_index("expireAt", expireAfterSeconds=0)
db["token_blacklist"].create_index([("jti", 1)])

class IdToken(BaseModel):
    token: str
    token_type: str = None

class AuthUser(BaseModel):
    username: str
    password: str

class User(BaseModel):
    username: Optional[str] = None
    email: str
    full_name: Optional[str] = None
    disabled: Optional[bool] = None
    google_id: Optional[str] = None
    facebook_id: Optional[str] = None


class UserInDB(User):
    hashed_password: str


class Settings(BaseModel):
    authjwt_secret_key: str = "secret"
    authjwt_denylist_enabled: bool = True
    authjwt_denylist_token_checks: set = {"access", "refresh"}
    access_expires: int = timedelta(minutes=1)
    refresh_expires: int = timedelta(minutes=30)


settings = Settings()

router = APIRouter()


@AuthJWT.load_config
def get_config():
    return settings


# Setup our redis connection for storing the denylist tokens
# redis_conn = Redis(host='localhost', port=6379, db=0, decode_responses=True)

# Create our function to check if a token has been revoked. In this simple
# case, we will just store the tokens jti (unique identifier) in redis.
# This function will return the revoked status of a token. If a token exists
# in redis and value is true, token has been revoked
@AuthJWT.token_in_denylist_loader
def check_if_token_in_denylist(decrypted_token):
    jti = decrypted_token['jti']
    coll = db["token_blacklist"]
    entry = coll.find_one({'jti': jti})
    # entry = redis_conn.get(jti)
    return entry and entry["blocked"] == True


def set_token_in_denylist(jti, ttl, blocked):
    coll = db["token_blacklist"]
    _ = coll.update({'jti': jti}, {'$set': {'expireAt': ttl, 'blocked': blocked}}, True)


@router.post('/token/')
def login(user: AuthUser, Authorize: AuthJWT = Depends()):
    if user.username != "test" or user.password != "test":
        raise HTTPException(status_code=401,detail="Bad username or password")

    access_token = Authorize.create_access_token(subject=user.username)
    refresh_token = Authorize.create_refresh_token(subject=user.username)
    return {"access_token": access_token, "refresh_token": refresh_token}

# Standard refresh endpoint. Token in denylist will not
# be able to access this endpoint
@router.post('/token-refresh/')
def refresh(Authorize: AuthJWT = Depends()):
    Authorize.jwt_refresh_token_required()

    current_user = Authorize.get_jwt_subject()
    new_access_token = Authorize.create_access_token(subject=current_user)
    return {"accessToken": new_access_token}

# Endpoint for revoking the current users access token
@router.delete('/access-revoke/')
def access_revoke(Authorize: AuthJWT = Depends()):
    Authorize.jwt_required()

    # Store the tokens in redis with the value true for revoked.
    # We can also set an expires time on these tokens in redis,
    # so they will get automatically removed after they expired.
    jti = Authorize.get_raw_jwt()['jti']
    # redis_conn.setex(jti,settings.access_expires,'true')
    set_token_in_denylist(jti, datetime.utcnow()+settings.access_expires, True)
    return {"detail": "Access token has been revoke"}

# Endpoint for revoking the current users refresh token
@router.delete('/refresh-revoke/')
def refresh_revoke(Authorize: AuthJWT = Depends()):
    Authorize.jwt_refresh_token_required()

    jti = Authorize.get_raw_jwt()['jti']
    # redis_conn.setex(jti, settings.refresh_expires, 'true')
    set_token_in_denylist(jti, datetime.utcnow()+settings.refresh_expires, True)
    return {"detail": "Refresh token has been revoke"}

# A token in denylist will not be able to access this any more
@router.get('/protected')
def protected(Authorize: AuthJWT = Depends()):
    Authorize.jwt_required()

    current_user = Authorize.get_jwt_subject()
    return {"user": current_user}


@router.post("/token-exchange/google/")
async def token_exchange_google(token: IdToken, Authorize: AuthJWT = Depends()):
    # (Receive token by HTTPS POST)
    # ...
    CLIENT_ID = "573578405019-4h2buo8de5evcl5ucb5akjf8u752s00l.apps.googleusercontent.com"

    try:
        # Specify the CLIENT_ID of the app that accesses the backend:
        idinfo = id_token.verify_oauth2_token(token.token, requests.Request(), CLIENT_ID)

        # Or, if multiple clients access the backend server:
        # idinfo = id_token.verify_oauth2_token(token, requests.Request())
        # if idinfo['aud'] not in [CLIENT_ID_1, CLIENT_ID_2, CLIENT_ID_3]:
        #     raise ValueError('Could not verify audience.')

        # If auth request is from a G Suite domain:
        # if idinfo['hd'] != GSUITE_DOMAIN_NAME:
        #     raise ValueError('Wrong hosted domain.')

        # ID token is valid. Get the user's Google Account ID from the decoded token.
        coll = db["user"]
        doc = coll.find_one({"googleId": idinfo["sub"]})
        if not doc:
            print("created")
            _ = coll.insert_one({"email": idinfo["email"], "googleId": idinfo["sub"], "avatarUrl": idinfo['picture']})
        doc = coll.find_one({"googleId": idinfo["sub"]})
        access_token = Authorize.create_access_token(subject=str(doc["_id"]))
        refresh_token = Authorize.create_refresh_token(subject=str(doc["_id"]))
        return {"accessToken": access_token, "refreshToken": refresh_token}
    except ValueError:
        # Invalid token
        pass


def user_authorize(user_id, Authorize: AuthJWT = Depends()):
    Authorize.jwt_required()
    master_user = Authorize.get_jwt_subject()
    user_exist = UserProfile.objects(sourceUserId=master_user, id=user_id).first()

    if not user_exist:
        logger.warning("user id [%s] not found", user_id)
        raise HTTPException(status_code=400, detail="user profile not found")

    return user_exist.to_dict()


def user_authenticate(source_user_id, Authorize: AuthJWT = Depends()):
    Authorize.jwt_required()
    master_user = Authorize.get_jwt_subject()
    logger.info(master_user)
    logger.info(source_user_id)
    if master_user != source_user_id:
        raise HTTPException(status_code=401, detail="user profile not found")

    return master_user