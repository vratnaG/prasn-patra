# from keycloak import KeycloakOpenID
from src.app.models.db_models import UserProfile
from fastapi import Depends, FastAPI, Header, HTTPException
from src.app.setting import KEYCLOAK_CLIENT, KEYCLOAK_SECRETE, KEYCLOAK_URL, KEYCLOAK_REALM, HASH_SECRETE
from src.app.utils.logger import logger
import hashlib
import hmac

# Configure client
# keycloak_openid = KeycloakOpenID(server_url=KEYCLOAK_URL,
#                     client_id=KEYCLOAK_CLIENT,
#                     realm_name=KEYCLOAK_REALM,
#                     client_secret_key=KEYCLOAK_SECRETE)
#
# # Get WellKnow
# # config_well_know = keycloak_openid.well_know()
#
#
# def validate_token(access_token: str = Header(...)):
#
#     KEYCLOAK_PUBLIC_KEY = keycloak_openid.public_key()
#     key = '-----BEGIN PUBLIC KEY-----\n' + KEYCLOAK_PUBLIC_KEY + '\n-----END PUBLIC KEY-----'
#     options = {"verify_signature": True, "verify_aud": False, "exp": True}
#     try:
#         token_info = keycloak_openid.decode_token(access_token, key=key, options=options)
#     except Exception as e:
#         logger.warning(e)
#         raise HTTPException(status_code=401, detail=str(e))
#
#     username = token_info["preferred_username"]
#
#     return username
#
#
# def validate_user(user_id: str, access_token: str = Header(...)):
#
#     KEYCLOAK_PUBLIC_KEY = keycloak_openid.public_key()
#     key = '-----BEGIN PUBLIC KEY-----\n' + KEYCLOAK_PUBLIC_KEY + '\n-----END PUBLIC KEY-----'
#     options = {"verify_signature": True, "verify_aud": False, "exp": True}
#     try:
#         token_info = keycloak_openid.decode_token(access_token, key=key, options=options)
#     except Exception as e:
#         logger.warning(e)
#         raise HTTPException(status_code=401, detail=str(e))
#
#     username = token_info["preferred_username"]
#     user_exist = UserProfile.objects(sourceUserId=username, id=user_id).first()
#
#     if not user_exist:
#         logger.warning("user id [%s] not found", user_id)
#         raise HTTPException(status_code=400, detail="user profile not found")
#
#     return user_exist.to_dict()
#
#
# def validate_source_user(source_user_id: str, access_token: str = Header(...)):
#
#     KEYCLOAK_PUBLIC_KEY = keycloak_openid.public_key()
#     key = '-----BEGIN PUBLIC KEY-----\n' + KEYCLOAK_PUBLIC_KEY + '\n-----END PUBLIC KEY-----'
#     options = {"verify_signature": True, "verify_aud": False, "exp": True}
#     try:
#         token_info = keycloak_openid.decode_token(access_token, key=key, options=options)
#     except Exception as e:
#         logger.warning(e)
#         raise HTTPException(status_code=401, detail=str(e))
#
#     username = token_info["preferred_username"]
#
#     if not username == source_user_id:
#         logger.warning("Unauthorised [%s]", source_user_id)
#         raise HTTPException(status_code=401, detail="Unauthorised")
#
#     return username


def verify_signature(message: bytes, signature: str, key: bytes = HASH_SECRETE.encode('utf-8')) -> bool:
    sign_function = hmac.digest(key, message, hashlib.sha256)
    generated_sign = sign_function.hex()
    generated_sign = int(generated_sign, 16) % (10 ** 6)
    logger.debug("Cal: [%s], Actual: [%s] ", generated_sign, signature)
    return generated_sign == int(signature)


def generate_key(message: bytes, key: bytes = HASH_SECRETE.encode('utf-8')):
    sign_function = hmac.digest(key, message, hashlib.sha256)
    return int(sign_function.hex(), 16) % (10 ** 6)