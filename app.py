import asyncio
import os
import sys
import tornado.web
from dotenv import load_dotenv

from src.handlers.user_handler import UserHandler
from src.handlers.log_ticket_handler import LogTicketHandler, AsyncGetManyLogTicketHandler
from src.handlers.test_handler import SyncHandler, AsyncHandler
from src.config.database_config import Base, engine
import src.models as models

load_dotenv()

async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("PostgreSQL connected & Tables verified")

def make_app():
    return tornado.web.Application(
        [
            (r"/users", UserHandler),
            (r"/users/([0-9]+)", UserHandler),
            (r"/log-tickets", LogTicketHandler),
            (r"/many-log-tickets-async", AsyncGetManyLogTicketHandler),
            (r"/sync", SyncHandler),
            (r"/async", AsyncHandler),
        ],
        debug=True,
    )

async def main():
    # 1. Init DB
    await init_db()

    # 2. START SERVER
    app = make_app()
    app.listen(8888)

    print("Server running at http://localhost:8888")
    
    # Wait forever
    await asyncio.Event().wait()

if __name__ == "__main__":
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
