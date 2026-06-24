import pytest
from src.services.user_service import UserService
from src.dto.user_dto import CreateUserDTO
from src.models.users import User

def test_create_user(db_session):
    # Clear any leftover data
    db_session.query(User).delete()
    db_session.commit()

    service = UserService(db_session)
    dto = CreateUserDTO(name="Alice", email="alice@example.com", age=25)
    
    # Create user
    user = service.create_user(dto)
    assert user.id is not None
    assert user.name == "Alice"
    assert user.email == "alice@example.com"
    assert user.age == 25

    # Verify user exists in DB
    saved_user = db_session.query(User).filter(User.id == user.id).first()
    assert saved_user is not None
    assert saved_user.email == "alice@example.com"

def test_create_user_duplicate_email(db_session):
    db_session.query(User).delete()
    db_session.commit()

    service = UserService(db_session)
    dto1 = CreateUserDTO(name="Alice", email="alice@example.com", age=25)
    service.create_user(dto1)

    # Creating user with same email should raise exception
    dto2 = CreateUserDTO(name="Bob", email="alice@example.com", age=30)
    with pytest.raises(Exception) as exc_info:
        service.create_user(dto2)
    
    assert str(exc_info.value) == "Email already exists"
