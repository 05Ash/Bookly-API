from typing import Optional, Dict, Any

from fastapi import Depends, HTTPException, Request, status
from fastapi.security.http import HTTPAuthorizationCredentials, HTTPBearer
from sqlmodel.ext.asyncio.session import AsyncSession

from .utils import decode_token
from ..db.redis import token_in_blocklist
from ..db.main import get_session

class TokenBearer(HTTPBearer):
    def __init__(self, auto_error: bool = True):
        super().__init__(auto_error=auto_error)

    async def __call__(self, request: Request) -> Optional[Dict[str, Any]]: #type: ignore
        creds: Optional[HTTPAuthorizationCredentials] = await super().__call__(request)

        if not creds:
            return None

        if creds.scheme != "Bearer":
                      raise HTTPException(
                status_code = status.HTTP_401_UNAUTHORIZED,
                detail = {"error": "This token is invalid or expired.",
                          "resolution" : "Plese get new token"
                }
            )

        token = creds.credentials

        token_data = decode_token(token)



        if not token_data:
            raise HTTPException(
                status_code = status.HTTP_401_UNAUTHORIZED,
                detail = {"error": "This token is invalid or has been expired.",
                          "resolution" : "Plese get new token"
                }
            )

        if await token_in_blocklist(token_data["jti"]):
            raise HTTPException(
                status_code = status.HTTP_401_UNAUTHORIZED,
                detail = {"error": "This token is invalid or has been revoked.",
                          "resolution" : "Plese get new token"
                }
            )


        self.verify_token_data(token_data)
        # print(token_data)

        return token_data

    def verify_token_data(self, token_data):
        raise NotImplementedError("Please Override this method in child classes")


class AccessTokenBearer(TokenBearer):
    def verify_token_data(self, token_data: dict) -> None:
        if token_data and token_data.get("refresh", None):
            raise HTTPException(
                status_code= status.HTTP_403_FORBIDDEN,
                detail= "Please provide an access token"
            )

class RefreshTokenBearer(TokenBearer):
    def verify_token_data(self, token_data: dict) -> None:
        if token_data and not token_data.get("refresh", None):
            raise HTTPException(
                status_code= status.HTTP_403_FORBIDDEN,
                detail= "Please provide a referesh token"
            )

def get_current_user(token_details: dict = Depends(AccessTokenBearer())
                     ,session: AsyncSession = Depends(get_session)):
    user_email = token_details["user"]["email"]



class RolesAuthorization():
     def set_role_to_cache(self):
          pass
