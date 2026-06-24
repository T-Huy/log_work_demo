import tornado.web


class BaseApiHandler(tornado.web.RequestHandler):
    def set_default_headers(self):
        # Set common headers for API
        self.set_header("Content-Type", "application/json")
        self.set_header("Access-Control-Allow-Origin", "*")
        self.set_header("Access-Control-Allow-Headers", "x-requested-with")
        self.set_header(
            "Access-Control-Allow-Methods", "POST, GET, OPTIONS, DELETE, PUT"
        )

    def options(self):
        # Support for CORS preflight requests
        self.set_status(204)
        self.finish()

    def write_error(self, status_code, **kwargs):
        self.set_status(status_code)
        self.write({"status": "error", "code": status_code, "message": self._reason})

    def success(self, data=None, message="Success", status_code=200):
        self.set_status(status_code)
        self.write({"status": "success", "message": message, "data": data})

    def fail(self, message="Error", status_code=400, error_code=None):
        self.set_status(status_code)
        self.write(
            {
                "status": "error",
                "message": message,
                "error_code": error_code or status_code,
            }
        )
