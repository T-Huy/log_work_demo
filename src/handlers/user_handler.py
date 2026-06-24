import json
from tornado.web import RequestHandler
from pydantic import ValidationError

from src.dto.user_dto import CreateUserDTO
from src.services.user_service import UserService
from src.config.database_config import get_db_session
from src.utils.api_response import success, error


class UserHandler(RequestHandler):

    async def post(self):
        try:
            body = json.loads(self.request.body)

            # 1. DTO validate
            dto = CreateUserDTO(**body)

            # 2. DB session
            async with get_db_session() as db:

                # 3. service layer
                service = UserService(db)
                user = await service.create_user(dto)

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
        
    async def get(self, user_id: int = None):
        try:
            async with get_db_session() as db:
                service = UserService(db)
                
                if user_id:
                    user = await service.get_user_by_id(user_id)
                    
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
                else:
                    users = await service.get_all_users()
                    return self.write(success([
                        {
                            "id": u.id,
                            "name": u.name,
                            "email": u.email,
                            "age": u.age
                        } for u in users
                    ]))
        except Exception as e:
            self.set_status(500)
            return self.write(error(
                message=str(e),
                status=500,
                path=self.request.uri
            ))

