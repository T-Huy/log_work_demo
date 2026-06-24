from sqlalchemy import extract
from sqlalchemy.orm import Session
from models.log_ticket import LogTicket
from typing import List, Tuple

class LogTicketRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, log_ticket: LogTicket) -> LogTicket:
        self.db.add(log_ticket)
        self.db.flush()
        return log_ticket

    def get_by_id(self, log_id: int) -> LogTicket:
        return self.db.query(LogTicket).filter(LogTicket.id == log_id).first()

    def search_logs(self, user_id: int, year: int = None, month: int = None, week: int = None, page: int = 1, page_size: int = 10) -> Tuple[List[LogTicket], int]:
        query = self.db.query(LogTicket).filter(LogTicket.user_id == user_id)

        if year:
            query = query.filter(extract('year', LogTicket.work_date) == year)
        if month:
            query = query.filter(extract('month', LogTicket.work_date) == month)
        if week:
            query = query.filter(extract('week', LogTicket.work_date) == week)

        total = query.count()
        
        offset = (page - 1) * page_size
        results = query.order_by(LogTicket.work_date.desc()).offset(offset).limit(page_size).all()

        return results, total
