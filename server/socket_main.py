"""Chay server FAMS (client - server qua socket TCP).

    python socket_main.py                     mo cua so server, cong 9999
    python socket_main.py --port 6000         doi cong
    python socket_main.py --host 127.0.0.1    chi nhan client tren cung may
    python socket_main.py --console           khong mo cua so, in nhat ky ra man hinh lenh
"""
import argparse
import asyncio
import logging
import sys
import threading
import time

from sqlalchemy.engine import make_url
from sqlalchemy.exc import SQLAlchemyError

from app.core.config import settings
from app.core.logging import setup_logging
from app.db.database import init_db
from app.jobs.scheduler import start_background_jobs
from app.modules.m06_attendance.socket_controller import warm_up
from app.socket_server import commands  # noqa: F401  (dang ky bang lenh)
from app.socket_server.server import SocketServer, local_ipv4

logger = logging.getLogger("fams.socket")


def _run_jobs() -> None:
    """Tac vu nen (tu dong dong phien qua han, don anh cu, gui email) chay trong mot luong rieng."""
    async def forever():
        start_background_jobs()
        await asyncio.Event().wait()

    asyncio.run(forever())


def _warm_up() -> None:
    try:
        warm_up()
        logger.info("Mo hinh nhan dien khuon mat da san sang")
    except Exception:
        logger.exception("Khong nap duoc mo hinh nhan dien khuon mat")


def _start_helpers() -> None:
    if not getattr(_start_helpers, "done", False):
        _start_helpers.done = True
        threading.Thread(target=_warm_up, name="fams-warm-up", daemon=True).start()
        threading.Thread(target=_run_jobs, name="fams-jobs", daemon=True).start()


def main() -> int:
    parser = argparse.ArgumentParser(description="Server FAMS qua socket TCP")
    parser.add_argument("--host", default=settings.SOCKET_HOST)
    parser.add_argument("--port", type=int, default=settings.SOCKET_PORT)
    parser.add_argument("--console", action="store_true", help="khong mo cua so")
    args = parser.parse_args()
    setup_logging(settings.LOG_LEVEL)

    url = make_url(settings.DATABASE_URL)
    database = f"PostgreSQL {url.host}:{url.port or 5432}/{url.database}"
    try:
        init_db()
    except SQLAlchemyError as exc:
        message = f"Khong ket noi duoc co so du lieu ({database}). Hay bat CSDL truoc roi chay lai."
        logger.error("%s %s", message, exc.__class__.__name__)
        if not args.console:
            from tkinter import Tk, messagebox
            Tk().withdraw()
            messagebox.showerror("FAMS Server", message)
        return 1

    if not args.console:
        from app.socket_server.window import ServerWindow
        ServerWindow(args.host, args.port, database=database, on_start=_start_helpers).run()
        return 0

    server = SocketServer(args.host, args.port)
    try:
        server.start()
    except OSError as exc:
        logger.error("Khong mo duoc cong %s: %s", args.port, exc)
        return 1
    shown = local_ipv4() if args.host == "0.0.0.0" else [args.host]
    logger.info("Dia chi IP: %s - socket TCP cong %s - Ctrl+C de dung", ", ".join(shown), server.port)
    _start_helpers()
    try:
        while True:          # sleep ngan de Ctrl+C co tac dung tren Windows
            time.sleep(1)
    except KeyboardInterrupt:
        server.stop()
    return 0


if __name__ == "__main__":
    sys.exit(main())
