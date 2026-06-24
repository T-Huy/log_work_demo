from time import time
from tornado.web import RequestHandler

from src.config.database_config import get_db_session
from src.utils.api_response import success, error

import asyncio
import time

class SyncHandler(RequestHandler):
    def get(self):
        time.sleep(1)
        self.write({"status": "success", "mode": "synchronous"})


class AsyncHandler(RequestHandler):
    async def get(self):
        await asyncio.sleep(1)
        self.write({"status": "success", "mode": "asynchronous"})