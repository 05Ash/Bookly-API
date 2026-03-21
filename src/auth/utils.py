from datetime import timedelta, datetime, timezone
import logging
from passlib.context import CryptContext
import jwt
from ..config import Config
import uuid


passwd_context = CryptContext(
    schemes= ["argon2"],
    deprecated = "auto"
)

def generate_password_hash(password: str) -> str:
    hash = passwd_context.hash(password)

    return hash


def verify_password(password: str, hash: str) -> bool:
    return passwd_context.verify(password, hash)


def create_access_token(user_data: dict, expiry: timedelta | None = None, refresh: bool = False):

    payload = {}
    # print(1,user_data)
    expire_time = datetime.now(timezone.utc) + (expiry if expiry is not None else timedelta(seconds= Config.ACCESS_TOKEN_EXPIRY))
    payload['user'] = user_data
    payload['exp'] = int(expire_time.timestamp())
    payload['jti'] = str(uuid.uuid4())
    payload['refresh'] = refresh

    # print("1", payload)
    token = jwt.encode(
        payload= payload,
        key = Config.JWT_SECRET,
        algorithm= Config.JWT_ALGORITHM
    )

    return token

def decode_token(token:str) -> dict:

    try:
        token_data = jwt.decode(
            jwt = token,
            key = Config.JWT_SECRET,
            algorithms= Config.JWT_ALGORITHM
        )
        print(token_data)
        return token_data

    except jwt.PyJWTError as e:
        logging.exception(e)
        return {}
