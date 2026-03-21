from datetime import timedelta, timezone, datetime
from fastapi import APIRouter, status, HTTPException, Depends
from fastapi.responses import JSONResponse
from .dependencies import AccessTokenBearer, RefreshTokenBearer
from .services import AuthServices
from . import schemas, models
from sqlmodel.ext.asyncio.session import AsyncSession
from .utils import create_access_token, verify_password
from ..db.main import get_session
from ..config import Config
from ..db.redis import add_jti_to_blocklist

auth_router = APIRouter()

auth_service = AuthServices()

@auth_router.post("/login", status_code = status.HTTP_200_OK)
async def user_login(user_data: schemas.UserLoginModel, session: AsyncSession = Depends(get_session)):
    # print(1)
    email = user_data.email
    password = user_data.password
    user = await auth_service.get_user_by_email(email, session)
    # print(user)
    if not user or not verify_password(password, user.password_hash):
        raise HTTPException(
            status_code = status.HTTP_403_FORBIDDEN,
            detail = "Invalid email or password"
        )
    access_token = create_access_token(
        user_data = {
            "email" : email,
            "user_uid": str(user.uid),
            "role": str(user.role)
        })

    # print(access_token)

    refresh_token = create_access_token(
        user_data = {
            "email" : email,
            "user_uid": str(user.uid),
            "role": str(user.role)
        },
        expiry = timedelta(days = Config.REFRESH_TOKEN_EXPIRY),
        refresh = True
    )
    # print(f"Config REFRESH_TOKEN_EXPIRY: {Config.REFRESH_TOKEN_EXPIRY}")
    # test_delta = timedelta(days=Config.REFRESH_TOKEN_EXPIRY)
    # print(f"Calculated Delta: {test_delta}")
    # print(refresh_token)

    return JSONResponse(
        content = {
            "message" : "Login Successful",
            "access_token" : access_token,
            "refresh_token" : refresh_token,

            "user":{
                "email": email,
                "uid" : str(user.uid)
            }
        }
    )


@auth_router.post('/signup', response_model = schemas.UserModel, status_code = status.HTTP_201_CREATED)
async def create_user_account(user_data: schemas.CreateUserModel, session: AsyncSession = Depends(get_session)) -> models.User:
    email = user_data.email
    user_exists = await auth_service.user_exists(email, session)
    print(email)
    if user_exists:
        raise  HTTPException(
            status_code = status.HTTP_403_FORBIDDEN,
            detail = f"User with {email} already exists"
        )
    new_user = await auth_service.create_user_account(user_data, session)
    return new_user

@auth_router.patch('/{email}', response_model = schemas.UserModel, status_code = status.HTTP_200_OK)
async def update_user(email: str, user_data: schemas.UpdateUserModel, session: AsyncSession = Depends(get_session)) -> models.User:
    updated_user = await auth_service.update_user(email, user_data, session)
    if updated_user is None:
        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "USER NOT FOUND"
        )

    return updated_user

@auth_router.delete('/{email}', status_code = status.HTTP_204_NO_CONTENT)
async def delete_user(email: str, session: AsyncSession = Depends(get_session)):
    is_deleted = await auth_service.delete_user(email, session)
    if is_deleted is False:
        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND
        )

    return None


@auth_router.get('/refresh_token')
async def get_new_access_token(token_details: dict = Depends(RefreshTokenBearer())):
    expiry_timestamp = token_details["exp"]
    if datetime.fromtimestamp(expiry_timestamp, tz = timezone.utc) > datetime.now(tz = timezone.utc):
        user_data = token_details["user"]
        new_access_token = create_access_token(user_data)
        return JSONResponse(
            content = {
                "access_token": new_access_token
            })
    raise HTTPException(
        status_code= status.HTTP_400_BAD_REQUEST,
        detail = "Invalid or expired access token"
    )

@auth_router.get('/logout')
async def revoke_token(token_details: dict = Depends(AccessTokenBearer())):

    jti = token_details["jti"]

    await add_jti_to_blocklist(jti)

    return JSONResponse(
        content = {
            "message": "Logged Out Successfully"
        },
        status_code = status.HTTP_200_OK
    )
