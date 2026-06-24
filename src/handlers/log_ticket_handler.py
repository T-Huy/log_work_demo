import json
import asyncio
from tornado.web import RequestHandler
from pydantic import ValidationError

from src.dto.log_ticket_dto import CreateLogTicketDTO, SearchLogTicketDTO
from src.services.log_ticket_service import LogTicketService
from src.config.database_config import get_db_session
from src.utils.api_response import success, error


def serialize_log_ticket(log_ticket):
    return {
        "id": log_ticket.id,
        "user_id": log_ticket.user_id,
        "work_date": str(log_ticket.work_date),
        "ticket_name": log_ticket.ticket_name,
        "status": log_ticket.status.value,
        "hours": log_ticket.hours,
        "note": log_ticket.note,
        "is_support": log_ticket.is_support,
    }

class LogTicketHandler(RequestHandler):
    async def get(self):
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

            async with get_db_session() as db:
                service = LogTicketService(db)
                result = await service.search_log_tickets(dto)

                items = []
                for log in result["items"]:
                    items.append(serialize_log_ticket(log))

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

    async def post(self):
        try:
            body = json.loads(self.request.body)

            # 1. DTO validate
            dto = CreateLogTicketDTO(**body)

            # 2. DB session
            async with get_db_session() as db:
                # 3. service layer
                service = LogTicketService(db)
                log_ticket = await service.create_log_ticket(dto)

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


class AsyncGetManyLogTicketHandler(RequestHandler):
    async def get(self):
        try:
            ticket_ids = [1, 2, 3, 4, 5]

            async def fetch_log_ticket(ticket_id: int):
                async with get_db_session() as db:
                    service = LogTicketService(db)
                    return await service.get_log_ticket_by_id(ticket_id)

            log_tickets = await asyncio.gather(
                *(fetch_log_ticket(ticket_id) for ticket_id in ticket_ids)
            )

            items = [serialize_log_ticket(log_ticket) for log_ticket in log_tickets if log_ticket]

            return self.write(success({
                "requested_ids": ticket_ids,
                "count": len(items),
                "items": items,
            }))

        except Exception as e:
            self.set_status(500)
            return self.write(error(
                message=str(e),
                status=500,
                path=self.request.uri
            ))
