from fastapi import APIRouter, status, HTTPException, Depends
from . import schemas, models
from typing import List, Sequence
from ..db.main import get_session
from sqlmodel.ext.asyncio.session import AsyncSession
from .services import BookService
from ..auth.dependencies import AccessTokenBearer


book_router = APIRouter(tags=["Books"])
book_service = BookService()
access_token_bearer = AccessTokenBearer()


@book_router.get('/', response_model=List[schemas.Book],
                 status_code=status.HTTP_200_OK)
async def get_all_books(session: AsyncSession = Depends(get_session),
                        user_details=Depends(access_token_bearer)) -> Sequence[models.Book]:
    books = await book_service.get_all_books(session)
    return books


@book_router.post('/', status_code=status.HTTP_201_CREATED,
                  response_model=schemas.Book,)
async def create_a_book(book_data: schemas.BookCreateModel,
                        session: AsyncSession = Depends(get_session),
                        user_details = Depends(access_token_bearer)) -> models.Book:
    new_book = await book_service.create_book(book_data, session)
    return new_book


@book_router.get('/{book_uid}',
                response_model=schemas.Book,
                status_code=status.HTTP_200_OK)
async def get_book(book_uid: str,
                   session: AsyncSession = Depends(get_session),
                   user_details = Depends(access_token_bearer)) -> models.Book:
    book = await book_service.get_book(book_uid, session)

    if book is not None:
        return book

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="BOOK NOT FOUND"
    )


@book_router.patch('/{book_uid}',
                   status_code=status.HTTP_200_OK,
                   response_model=schemas.Book)
async def update_book(book_uid: str,
                      book_update_data: schemas.BookUpdateModel,
                      session: AsyncSession = Depends(get_session),
                      user_details = Depends(access_token_bearer)) -> models.Book:
    book = await book_service.update_book(book_uid, book_update_data, session)

    if book is not None:

        return book

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="BOOK NOT FOUND"
    )


@book_router.delete('/{book_uid}',
                    status_code=status.HTTP_204_NO_CONTENT)
async def delete_book(book_uid: str,
                      session: AsyncSession = Depends(get_session),
                      user_details = Depends(access_token_bearer)):
    book_deleted = await book_service.delete_book(book_uid, session)
    if book_deleted:
        return None
    else:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="BOOK NOT FOUND"
        )
