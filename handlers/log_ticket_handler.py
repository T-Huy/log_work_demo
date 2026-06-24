import json
from tornado.web import RequestHandler
from pydantic import ValidationError

from dto.log_ticket_dto import CreateLogTicketDTO, SearchLogTicketDTO
from services.log_ticket_service import LogTicketService
from config.database_config import get_db_session
from utils.api_response import success, error

class LogTicketHandler(RequestHandler):
    def get(self):
        try:
            # Get query params
            user_id = self.get_query_argument("user_id", None)
            year = self.get_query_argument("year", None)
            month = self.get_query_argument("month", None)
            week = self.get_query_argument("week", None)
            page = self.get_query_argument("page", 1)
            page_size = self.get_query_argument("page_size", 10)

            # Validate query params
            params = {
                "user_id": int(user_id) if user_id else None,
                "year": int(year) if year else None,
                "month": int(month) if month else None,
                "week": int(week) if week else None,
                "page": int(page),
                "page_size": int(page_size)
            }

            dto = SearchLogTicketDTO(**{k: v for k, v in params.items() if v is not None})

            with get_db_session() as db:
                service = LogTicketService(db)
                result = service.search_log_tickets(dto)

                items = []
                for log in result["items"]:
                    items.append({
                        "id": log.id,
                        "user_id": log.user_id,
                        "work_date": str(log.work_date),
                        "ticket_name": log.ticket_name,
                        "status": log.status.value,
                        "hours": log.hours,
                        "note": log.note,
                        "is_support": log.is_support
                    })

                return self.write(success({
                    "total_count": result["total_count"],
                    "page": result["page"],
                    "page_size": result["page_size"],
                    "items": items
                }))

        except ValueError as e:
            self.set_status(400)
            return self.write(error(message="Invalid parameters", status=400, path=self.request.uri))
        except ValidationError as e:
            self.set_status(400)
            return self.write(error(message=str(e), status=400, path=self.request.uri))
        except Exception as e:
            self.set_status(500)
            return self.write(error(message=str(e), status=500, path=self.request.uri))

    def post(self):
        try:
            body = json.loads(self.request.body)

            # 1. DTO validate
            dto = CreateLogTicketDTO(**body)

            # 2. DB session
            with get_db_session() as db:
                # 3. service layer
                service = LogTicketService(db)
                log_ticket = service.create_log_ticket(dto)

                return self.write(success({
                    "id": log_ticket.id,
                    "user_id": log_ticket.user_id,
                    "work_date": str(log_ticket.work_date),
                    "ticket_name": log_ticket.ticket_name,
                    "status": log_ticket.status.value,
                    "hours": log_ticket.hours,
                    "note": log_ticket.note,
                    "is_support": log_ticket.is_support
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
            return self.write(error(
                message=str(e),
                status=500,
                path=self.request.uri
            ))
