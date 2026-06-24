from sqlalchemy import Column, Integer, String
from src.config.database_config import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    age = Column(Integer, nullable=False)

    def to_dict(self):
        #Convert SQLAlchemy model to a serializable dictionary.
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "age": self.age
        }
