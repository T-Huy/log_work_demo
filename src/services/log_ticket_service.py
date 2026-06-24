from sqlalchemy.ext.asyncio import AsyncSession
from src.models.log_ticket import LogTicket
from src.repositories.log_ticket_repository import LogTicketRepository
from src.dto.log_ticket_dto import CreateLogTicketDTO, SearchLogTicketDTO
from typing import Dict, Any

class LogTicketService:
    def __init__(self, db: AsyncSession):
        self.repository = LogTicketRepository(db)

    async def create_log_ticket(self, dto: CreateLogTicketDTO) -> LogTicket:
        log_ticket = LogTicket(
            user_id=dto.user_id,
            work_date=dto.work_date,
            ticket_name=dto.ticket_name,
            status=dto.status,
            hours=dto.hours,
            note=dto.note,
            is_support=dto.is_support
        )
        return await self.repository.create(log_ticket)

    async def get_log_ticket_by_id(self, log_ticket_id: int):
        return await self.repository.get_by_id(log_ticket_id)

    async def search_log_tickets(self, dto: SearchLogTicketDTO) -> Dict[str, Any]:
        logs, total = await self.repository.search_logs(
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
