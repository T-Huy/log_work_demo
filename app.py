import os
from sqlalchemy import create_engine, text
import tornado.ioloop
import tornado.web
from dotenv import load_dotenv

from handlers.user_handler import UserHandler
from handlers.log_ticket_handler import LogTicketHandler
from handlers.test_handler import SyncHandler, AsyncHandler
from config.database_config import Base
import models

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")

engine = create_engine(DATABASE_URL, pool_pre_ping=True)


def make_app():
    return tornado.web.Application(
        [
            (r"/users", UserHandler),
            (r"/users/([0-9]+)", UserHandler),
            (r"/log-tickets", LogTicketHandler),
            (r"/sync", SyncHandler),
            (r"/async", AsyncHandler),
        ],
        debug=True,
    )


if __name__ == "__main__":

    # CHECK DATABASE CONNECTION
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        print("PostgreSQL connected successfully")
    except Exception as e:
        print("PostgreSQL connection failed:", e)
        exit(1)

    # CREATE TABLE
    Base.metadata.create_all(bind=engine)

    #3. START SERVER
    app = make_app()
    app.listen(8888)

    print("Server running at http://localhost:8888")
    tornado.ioloop.IOLoop.current().start()