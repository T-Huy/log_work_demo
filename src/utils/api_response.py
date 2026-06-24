from datetime import datetime


def success(data=None, message="OK", status=200):
    return {
        "status": status,
        "message": message,
        "data": data
    }


def error(message="Error", status=500, path=None):
    return {
        "status": status,
        "message": message,
        "path": path,
        "timestamp": datetime.utcnow().isoformat()
    }