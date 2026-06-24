import json
import os
import sys
from datetime import date
from typing import Optional

import tornado.ioloop
import tornado.web
from dotenv import load_dotenv
from pydantic import BaseModel, Field, ValidationError
from sqlalchemy import Boolean, Column, Date, Enum, Float, Integer, String, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from src.enums.ticket_status import TicketStatus
from src.utils.api_response import error, success


load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise ValueError("DATABASE_URL is not set")

if DATABASE_URL.startswith("postgresql://"):
    DATABASE_URL = DATABASE_URL.replace("postgresql://", "postgresql+psycopg2://", 1)

engine = create_engine(
    DATABASE_URL,
    pool_size=20,
    max_overflow=10,
    pool_pre_ping=True,
)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False,
)

Base = declarative_base()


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


class CreateLogTicketDTO(BaseModel):
    user_id: int
    work_date: date
    ticket_name: str = Field(..., min_length=1, max_length=100)
    status: TicketStatus
    hours: float = Field(..., gt=0)
    note: Optional[str] = Field(None, max_length=255)
    is_support: bool = False


def init_db() -> None:
    Base.metadata.create_all(bind=engine)


class SyncGetManyLogTicketHandler(tornado.web.RequestHandler):
    def post(self):
        
        try:
            body = json.loads(self.request.body)
            dto = CreateLogTicketDTO(**body)

            db = SessionLocal()
            try:
                log_ticket = LogTicket(
                    user_id=dto.user_id,
                    work_date=dto.work_date,
                    ticket_name=dto.ticket_name,
                    status=dto.status,
                    hours=dto.hours,
                    note=dto.note,
                    is_support=dto.is_support,
                )
                db.add(log_ticket)
                db.flush()
                db.commit()

                return self.write(
                    success(
                        {
                            "id": log_ticket.id,
                            "user_id": log_ticket.user_id,
                            "work_date": str(log_ticket.work_date),
                            "ticket_name": log_ticket.ticket_name,
                            "status": log_ticket.status.value,
                            "hours": log_ticket.hours,
                            "note": log_ticket.note,
                            "is_support": log_ticket.is_support,
                        }
                    )
                )
            except Exception:
                db.rollback()
                raise
            finally:
                db.close()

        except ValidationError as e:
            self.set_status(400)
            return self.write(error(message=str(e), status=400, path=self.request.uri))
        except Exception as e:
            self.set_status(500)
            return self.write(error(message=str(e), status=500, path=self.request.uri))

    def get(self):
        db = SessionLocal()

        try:
            ids = [1, 2, 3, 4, 5]

            result = []

            for ticket_id in ids:
                ticket = (
                    db.query(LogTicket)
                    .filter(LogTicket.id == ticket_id)
                    .first()
                )

                if ticket:
                    result.append(
                        {
                            "id": ticket.id,
                            "user_id": ticket.user_id,
                            "work_date": str(ticket.work_date),
                            "ticket_name": ticket.ticket_name,
                            "status": ticket.status.value,
                            "hours": ticket.hours,
                            "note": ticket.note,
                            "is_support": ticket.is_support,
                        }
                    )

            return self.write(success(result))

        except Exception as e:
            self.set_status(500)
            return self.write(
                error(
                    message=str(e),
                    status=500,
                    path=self.request.uri,
                )
            )
        finally:
            db.close()
        

def make_app():
    return tornado.web.Application(
        [
            (r"/many-log-tickets-sync", SyncGetManyLogTicketHandler),
        ],
        debug=True,
    )


def main():
    if sys.platform == "win32":
        asyncio = __import__("asyncio")
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

    init_db()
    app = make_app()
    app.listen(8889)
    print("Sync server running at http://localhost:8889")
    tornado.ioloop.IOLoop.current().start()


if __name__ == "__main__":
    main()