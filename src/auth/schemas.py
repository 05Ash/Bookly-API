from datetime import datetime
import uuid
from pydantic import BaseModel, ConfigDict, alias_generators
from pydantic_partial import PartialModelMixin
from sqlmodel import Field



class BaseSchema(BaseModel):
    model_config = ConfigDict(
        # Generates camel case to frontend
        alias_generator = alias_generators.to_camel,
        # Allow reading data from ORM
        from_attributes= True,
        coerce_numbers_to_str = True,
        str_strip_whitespace = True,
        populate_by_name = True
    )
    first_name: str
    last_name: str
    username: str = Field(min_length=3, max_length= 20)
    email: str = Field(max_length= 40)
    role: str = Field(default = "user", sa_column_kwargs = {'server_default' : 'user'})

class UserModel(BaseSchema):
    uid: uuid.UUID
    created_at: datetime
    updated_at: datetime

class CreateUserModel(PartialModelMixin, BaseSchema):
    password: str = Field(min_length = 6)


class UpdateUserModel(CreateUserModel.as_partial()):
    pass

class UserLoginModel(BaseModel):
    email: str = Field(max_length = 40)
    password: str = Field(min_length = 6)
