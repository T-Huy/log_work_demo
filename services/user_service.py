from models.users import User
from repositories.user_repository import UserRepository


class UserService:

    def __init__(self, db):
        self.repo = UserRepository(db)

    def create_user(self, dto):
        # check duplicate email
        existing = self.repo.get_by_email(dto.email)
        if existing:
            raise Exception("Email already exists")

        user = User(
            name=dto.name,
            email=dto.email,
            age=dto.age
        )

        return self.repo.create(user)