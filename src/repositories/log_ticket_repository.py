from sqlalchemy import select, func, and_, extract
from sqlalchemy.ext.asyncio import AsyncSession
from src.models.log_ticket import LogTicket
from typing import List, Tuple

class LogTicketRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, log_ticket: LogTicket) -> LogTicket:
        self.db.add(log_ticket)
        await self.db.flush()
        return log_ticket

    async def get_by_id(self, log_ticket_id: int):
        stmt = select(LogTicket).where(LogTicket.id == log_ticket_id)
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def search_logs(
        self,
        user_id: int = None,
        year: int = None,
        month: int = None,
        week: int = None,
        page: int = 1,
        page_size: int = 10
    ) -> Tuple[List[LogTicket], int]:
        filters = []
        if user_id:
            filters.append(LogTicket.user_id == user_id)
        if year:
            filters.append(extract('year', LogTicket.work_date) == year)
        if month:
            filters.append(extract('month', LogTicket.work_date) == month)
        if week:
            # PostgreSQL specific: extract(week from date)
            filters.append(extract('week', LogTicket.work_date) == week)

        query = select(LogTicket).where(and_(*filters))
        
        # Get total count
        count_query = select(func.count()).select_from(query.subquery())
        total = await self.db.scalar(count_query)

        # Pagination
        query = query.offset((page - 1) * page_size).limit(page_size)
        result = await self.db.execute(query)
        logs = result.scalars().all()

        return logs, total
