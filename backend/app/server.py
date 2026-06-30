from __future__ import annotations

import argparse

from backend.app.http_api import make_http_server


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="aios-task-server")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args(argv)

    server = make_http_server(host=args.host, port=args.port)
    print(f"AIOS Task API listening on http://{args.host}:{args.port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        return 0
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
