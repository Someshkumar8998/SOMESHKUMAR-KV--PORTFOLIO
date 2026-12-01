Set-Content -Path api/index.py -Value @'
import os
import sys
from urllib.parse import parse_qsl, urlencode

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import application


def app(environ, start_response):
    # Rewrite anuppina "__p" query param-la irundhu original path-a restore panrom
    pairs = parse_qsl(environ.get("QUERY_STRING", ""), keep_blank_values=True)
    original = None
    rest = []
    for key, value in pairs:
        if key == "__p" and original is None:
            original = value
        else:
            rest.append((key, value))
    if original is not None:
        environ["PATH_INFO"] = "/" + original.lstrip("/")
        environ["QUERY_STRING"] = urlencode(rest)
    return application(environ, start_response)
'@