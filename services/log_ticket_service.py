from sqlalchemy.orm import Session
from models.log_ticket import LogTicket
from repositories.log_ticket_repository import LogTicketRepository
from dto.log_ticket_dto import CreateLogTicketDTO, SearchLogTicketDTO
from typing import Dict, Any

class LogTicketService:
    def __init__(self, db: Session):
        self.repository = LogTicketRepository(db)

    def create_log_ticket(self, dto: CreateLogTicketDTO) -> LogTicket:
        log_ticket = LogTicket(
            user_id=dto.user_id,
            work_date=dto.work_date,
            ticket_name=dto.ticket_name,
            status=dto.status,
            hours=dto.hours,
            note=dto.note,
            is_support=dto.is_support
        )
        return self.repository.create(log_ticket)

    def search_log_tickets(self, dto: SearchLogTicketDTO) -> Dict[str, Any]:
        logs, total = self.repository.search_logs(
            user_id=dto.user_id,
            year=dto.year,
            month=dto.month,
            week=dto.week,
            page=dto.page,
            page_size=dto.page_size
        )

        return {
            "total_count": total,
            "page": dto.page,
            "page_size": dto.page_size,
            "items": logs
        }
