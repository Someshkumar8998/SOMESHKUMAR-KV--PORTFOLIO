import os
import sys
from urllib.parse import parse_qs

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import application


def app(environ, start_response):
    # Vercel rewrite pannina path (/api/index) bathila, original path-a restore panrom
    path = environ.get("PATH_INFO", "") or ""
    if path in ("/api/index", "/api/index/"):
        original = (
            environ.get("HTTP_X_VERCEL_FORWARDED_PATH")
            or environ.get("HTTP_X_MATCHED_PATH")
            or environ.get("HTTP_X_INVOKE_PATH")
        )
        if original:
            environ["PATH_INFO"] = original.split("?")[0]
        else:
            environ["PATH_INFO"] = "/"
    return application(environ, start_response)