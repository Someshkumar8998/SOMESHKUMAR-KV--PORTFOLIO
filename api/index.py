import os
import sys
from urllib.parse import parse_qsl, urlencode

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import application


def app(environ, start_response):
    pairs = parse_qsl(environ.get("QUERY_STRING", ""), keep_blank_values=True)

    # Debug: /?__debug=1 open pannina request info kaattum
    if any(k == "__debug" for k, _ in pairs):
        lines = [
            "PATH_INFO=" + environ.get("PATH_INFO", ""),
            "QUERY_STRING=" + environ.get("QUERY_STRING", ""),
        ]
        for k, v in environ.items():
            if k.startswith("HTTP_X_"):
                lines.append(k + "=" + str(v))
        body = "\n".join(lines).encode()
        start_response("200 OK", [("Content-Type", "text/plain")])
        return [body]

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