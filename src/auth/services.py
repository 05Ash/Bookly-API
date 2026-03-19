
from fastapi import HTTPException, status
from sqlmodel import select
from .models import User
from .schemas import CreateUserModel, UpdateUserModel
from sqlmodel.ext.asyncio.session import AsyncSession
from .utils import generate_password_hash

class AuthServices():
    async def get_user_by_email(self, email: str, session: AsyncSession):

        statement = select(User).where(User.email == email)

        result = await session.exec(statement)

        user = result.one_or_none()

        return user

    async def user_exists(self, email: str, session: AsyncSession):
        user = await self.get_user_by_email(email, session)

        return True if user is not None else False

    async def create_user_account(self, user_data: CreateUserModel, session: AsyncSession):

        user_exist = await self.get_user_by_email(user_data.email, session)

        user_data_dict = user_data.model_dump()

        new_user = User(
            **user_data_dict
        )
        new_user.password_hash = generate_password_hash(user_data_dict["password"])

        session.add(new_user)

        await session.commit()

        await session.refresh(new_user )

        return new_user

    async def update_user(self, email: str, user_data: UpdateUserModel, session: AsyncSession):

        user_to_update = await self.get_user_by_email(email, session)

        if user_to_update is None:
            return None

        update_data_dict = user_data.model_dump(exclude_unset = True)



        if "password" in update_data_dict:
            password = update_data_dict.pop("password")
            if password:
                update_data_dict["password_hash"] = generate_password_hash(password)


        for k,v in update_data_dict.items():
            setattr(user_to_update, k, v)
        try:
            await session.commit()
            await session.refresh(user_to_update)
        except Exception as e:
            await session.rollback()
            raise e


        return user_to_update


    async def delete_user(self, email: str, session: AsyncSession):
        user_to_delete = await self.get_user_by_email(email, session)

        if user_to_delete is None:
            return False

        await session.delete(user_to_delete)

        await session.commit()

        return True
