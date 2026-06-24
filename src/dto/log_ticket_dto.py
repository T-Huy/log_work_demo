from pydantic import BaseModel, Field
from datetime import date
from typing import Optional
from src.enums.ticket_status import TicketStatus

class CreateLogTicketDTO(BaseModel):
    user_id: int
    work_date: date
    ticket_name: str = Field(..., min_length=1, max_length=100)
    status: TicketStatus
    hours: float = Field(..., gt=0)
    note: Optional[str] = Field(None, max_length=255)
    is_support: bool = False

class SearchLogTicketDTO(BaseModel):
    user_id: int
    year: Optional[int] = None
    month: Optional[int] = Field(None, ge=1, le=12)
    week: Optional[int] = Field(None, ge=1, le=53)
    page: int = Field(1, ge=1)
    page_size: int = Field(10, ge=1, le=100)
