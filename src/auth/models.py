from datetime import datetime
from typing import Optional
import uuid
from pydantic import EmailStr
from sqlmodel import SQLModel, Field, Relationship
import sqlalchemy.dialects.postgresql as pg
from sqlalchemy import text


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
    username: str = Field(
                            min_length = 3,
                            max_length = 20,
                            unique = True,
                            index = True,
                            description = 'Username should be between 3 and 20 characters'
                            )
    is_verified: bool = Field(default=False, description = "Has the user's email been confirmed?")
    created_at: datetime = Field(
                                    sa_type = pg.TIMESTAMP,
                                    sa_column_kwargs = {'server_default' : text("now()")},
                                    default_factory= datetime.now,
                                    nullable= False
                                )
    updated_at: datetime = Field(
                                    sa_type = pg.TIMESTAMP,
                                    sa_column_kwargs = {
                                        'server_default' : text("now()"),
                                        'onupdate' : text("now()")
                                    },
                                    default_factory= datetime.now,
                                    nullable= False
                                )
    role: str = Field(
                        sa_type = pg.VARCHAR,
                        default = 'user',
                        sa_column_kwargs = {'server_default' : text("'user'")}
    )

    def __repr__(self):
        return f"<User {self.username}>"

class Role(SQLModel, table=True):
    __tablename__= "roles" # type : ignore
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(unique=True, index=True)

class Permission(SQLModel, table=True):
    __tablename__ = "permissions" # type : ignore
    id: Optional[int] = Field(default=None, primary_key=True)
    action: str = Field(unique=True)

class RolePermission(SQLModel, table=True):
    __tablename__ = "role_permissions" # type : ignore
    role_id : int = Field(foreign_key="roles.id", primary_key=True)
    perm_id : int = Field(foreign_key="permissions.id", primary_key=True)
    scope : str
    role: "Role" = Relationship(back_populates="permissions")
    permission: "Permission" = Relationship(back_populates="roles")
