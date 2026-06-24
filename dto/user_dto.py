from pydantic import BaseModel, EmailStr, Field

class CreateUserDTO(BaseModel):
    name: str = Field(min_length=2, max_length=50)
    email: EmailStr
    age: int = Field(ge=0, le=120)