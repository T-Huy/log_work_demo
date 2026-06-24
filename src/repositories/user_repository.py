from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from src.models.users import User


class UserRepository:

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_all(self):
        stmt = select(User)
        result = await self.db.execute(stmt)
        return result.scalars().all()

    async def get_by_id(self, user_id: int):
        stmt = select(User).where(User.id == user_id)
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def get_by_email(self, email: str):
        stmt = select(User).where(User.email == email)
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def create(self, user: User):
        self.db.add(user)
        await self.db.flush()
        return user
