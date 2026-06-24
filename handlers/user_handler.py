import json
from tornado.web import RequestHandler
from pydantic import ValidationError

from dto.user_dto import CreateUserDTO
from services.user_service import UserService
from config.database_config import get_db_session
from utils.api_response import success, error


class UserHandler(RequestHandler):

    def post(self):
        try:
            body = json.loads(self.request.body)

            # 1. DTO validate
            dto = CreateUserDTO(**body)

            # 2. DB session
            with get_db_session() as db:

                # 3. service layer
                service = UserService(db)
                user = service.create_user(dto)

                return self.write(success({
                    "id": user.id,
                    "name": user.name,
                    "email": user.email,
                    "age": user.age
                }))

        except ValidationError as e:
            self.set_status(400)
            return self.write(error(
                message=str(e),
                status=400,
                path=self.request.uri
            ))

        except Exception as e:
            self.set_status(500)
            return self.write(error (
                message=str(e),
                status=500,
                path=self.request.uri
            ))
        
    def get(self, user_id: int):
        try:
            with get_db_session() as db:
                service = UserService(db)
                user = service.get_user_by_id(user_id)
                
                if not user:
                    self.set_status(404)
                    return self.write(error(
                        message="User not found",
                        status=404,
                        path=self.request.uri
                    ))
                
                return self.write(success({
                    "id": user.id,
                    "name": user.name,
                    "email": user.email,
                    "age": user.age
                }))
        except Exception as e:
            self.set_status(500)
            return self.write(error(
                message=str(e),
                status=500,
                path=self.request.uri
            ))

