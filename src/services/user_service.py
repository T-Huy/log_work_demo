from src.models.users import User
from src.repositories.user_repository import UserRepository


class UserService:

    def __init__(self, db):
        self.repo = UserRepository(db)

    async def create_user(self, dto):
        # check duplicate email
        existing = await self.repo.get_by_email(dto.email)
        if existing:
            raise Exception("Email already exists")

        user = User(
            name=dto.name,
            email=dto.email,
            age=dto.age
        )

        return await self.repo.create(user)

    async def get_user_by_id(self, user_id):
        return await self.repo.get_by_id(user_id)

    async def get_all_users(self):
        return await self.repo.get_all()