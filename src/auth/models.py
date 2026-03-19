from datetime import datetime
from typing import Annotated
import uuid
from pydantic import EmailStr, StringConstraints
from sqlmodel import SQLModel, Field
import sqlalchemy.dialects.postgresql as pg


class User(SQLModel, table = True):
    __tablename__ = "users" # type: ignore

    uid: uuid.UUID = Field(
        sa_type = pg.UUID,
        nullable = False,
        primary_key = True,
        default_factory = uuid.uuid1
    )
    first_name: str
    last_name: str
    email: EmailStr
    password_hash: str = Field(exclude = True)
    username: Annotated[
                        str,
                        StringConstraints(min_length=3, max_length=20, strip_whitespace=True),
                        Field(description = 'Username should be of min length 3 and max length 20')
                        ]
    is_verified: Annotated[bool, Field(default=False, description = "Has the user's email been confirmed?")]
    created_at: datetime = Field(
                                    sa_type = pg.TIMESTAMP,
                                    default_factory= datetime.now,
                                    nullable= False
                                )
    updated_at: datetime = Field(
                                    sa_type = pg.TIMESTAMP,
                                    default_factory= datetime.now,
                                    nullable= False
                                )

    def __repr__(self):
        return f"<User {self.username}>"
