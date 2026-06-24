from sqlalchemy import Column, Date, Enum, Integer, String, Float, Boolean
from src.config.database_config import Base
from src.enums.ticket_status import TicketStatus

class LogTicket(Base):
    __tablename__ = "log_tickets"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False)
    work_date = Column(Date, nullable=False)
    ticket_name = Column(String(100), nullable=False)
    status = Column(Enum(TicketStatus), nullable=False)
    hours = Column(Float, nullable=False)
    note = Column(String(255), nullable=True)
    is_support = Column(Boolean, nullable=False, default=False)