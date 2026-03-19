from pydantic import BaseModel, ConfigDict, alias_generators
from datetime import date, datetime
import uuid
from pydantic_partial import PartialModelMixin

class BaseSchema(BaseModel):
    model_config = ConfigDict(
        alias_generator = alias_generators.to_camel,
        from_attributes = True,
        coerce_numbers_to_str = True,
        str_strip_whitespace = True,
        populate_by_name = True
    )
    title: str
    author: str
    publisher: str
    published_date: date
    page_count: int
    language: str

class Book(BaseSchema):
    uid: uuid.UUID
    created_at: datetime
    updated_at: datetime

class BookCreateModel(PartialModelMixin, BaseSchema):
    pass


class BookUpdateModel(BookCreateModel.as_partial()):
    pass
