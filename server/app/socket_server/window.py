"""Cua so cua server: dia chi IP, cong phuc vu, client dang ket noi va nhat ky goi tin.

Luong cua client KHONG dung cham vao giao dien (Tkinter chi an toan trong luong chinh): chung bo tin
vao hang doi, cua so lay ra moi 150 ms.
"""
import ctypes
import queue
import socket
import sys
import tkinter as tk
from collections.abc import Callable
from tkinter import font, messagebox, ttk

from app.socket_server.server import ConnectionLog, PacketLog, SocketServer, local_ipv4

_REFRESH_MS = 150
_MAX_ROWS = 500
_GREEN, _RED, _BLUE = "#15803d", "#b91c1c", "#1d4ed8"


def _sharp_on_scaled_screens() -> None:
    """Man hinh phong 125%, 150%...: tu ve theo dung ti le thay vi de Windows keo gian cho mo."""
    if sys.platform == "win32":
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except OSError:
            pass                     # da duoc dat truoc do


def _reason(reason: str) -> str:
    """Ly do dong ket noi (nhat ky ghi khong dau) -> cau hien tren cua so."""
    if reason.startswith("goi tin sai dinh dang"):
        return "gói tin không phải của FAMS"
    if reason.startswith("mat ket noi"):
        return "mất kết nối với client"
    return {"server dung": "server dừng"}.get(reason, "client ngắt kết nối")


def _size(count: int) -> str:
    return "—" if count == 0 else f"{count} B" if count < 1024 else f"{count / 1024:.1f} KB"


class ServerWindow:
    def __init__(self, host: str, port: int, *, database: str,
                 on_start: Callable[[], None] = lambda: None):
        self._events: queue.SimpleQueue[PacketLog | ConnectionLog | None] = queue.SimpleQueue()
        self._server = SocketServer(host, port, on_change=lambda: self._events.put(None),
                                    on_packet=self._events.put, on_connection=self._events.put)
        self._on_start = on_start
        self._logs: dict[str, PacketLog] = {}

        _sharp_on_scaled_screens()
        self.root = tk.Tk()
        self.root.title("FAMS Server — máy chủ điểm danh (socket TCP)")
        self._scale = self.root.winfo_fpixels("1i") / 96
        self.root.geometry(f"{self._px(1120)}x{self._px(740)}")
        self.root.minsize(self._px(900), self._px(560))
        ttk.Style().configure("Treeview", rowheight=font.nametofont("TkDefaultFont").metrics("linespace") + 6)
        self.root.protocol("WM_DELETE_WINDOW", self._close)
        self._port = tk.StringVar(value=str(port))
        self._status = tk.StringVar()
        self._socket_text = tk.StringVar()
        self._count = tk.StringVar()
        self._build(host, database)
        self._render_status()
        self.root.after(_REFRESH_MS, self._drain)

    def _px(self, size: int) -> int:
        return round(size * self._scale)

    def run(self) -> None:
        self._start()
        self.root.mainloop()

    # ---------------- Giao dien ----------------

    def _build(self, host: str, database: str) -> None:
        top = ttk.Frame(self.root, padding=(14, 12, 14, 6))
        top.pack(fill="x")
        left = ttk.Frame(top)
        left.pack(side="left", fill="x", expand=True)
        self._status_label = tk.Label(left, textvariable=self._status, font=("Segoe UI", 15, "bold"), anchor="w")
        self._status_label.pack(anchor="w")
        tk.Label(left, textvariable=self._socket_text, font=("Consolas", 12), justify="left", anchor="w").pack(anchor="w", pady=(4, 0))
        others = local_ipv4()[1:]
        note = f"Tên máy: {socket.gethostname()}    Cơ sở dữ liệu: {database}"
        if others and host == "0.0.0.0":
            note += f"\nCác IP khác của máy (card ảo, Docker…): {', '.join(others)}"
        tk.Label(left, text=note, fg="#475569", justify="left", anchor="w").pack(anchor="w", pady=(4, 0))

        right = ttk.Frame(top)
        right.pack(side="right", anchor="n")
        ttk.Label(right, text="Cổng (port)").grid(row=0, column=0, padx=(0, 6))
        self._port_entry = ttk.Entry(right, textvariable=self._port, width=8)
        self._port_entry.grid(row=0, column=1, padx=(0, 10))
        self._toggle = ttk.Button(right, command=self._toggle_server, width=14)
        self._toggle.grid(row=0, column=2)

        panes = ttk.PanedWindow(self.root, orient="vertical")
        panes.pack(fill="both", expand=True, padx=14, pady=(4, 12))

        clients = ttk.Frame(panes)
        ttk.Label(clients, textvariable=self._count, font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(2, 3))
        self._clients = self._table(clients, 4, [
            ("ip", "IP client", 150), ("port", "Cổng client", 95), ("user", "Tài khoản đăng nhập", 250),
            ("role", "Vai trò", 120), ("since", "Kết nối lúc", 110), ("packets", "Số gói tin", 90)])
        panes.add(clients, weight=1)

        logs = ttk.Frame(panes)
        ttk.Label(logs, text="Nhật ký gói tin (chọn một dòng để xem nội dung)",
                  font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(6, 3))
        self._packets = self._table(logs, 8, [
            ("at", "Giờ", 80), ("client", "Client", 160), ("user", "Tài khoản", 180),
            ("command", "Lệnh", 190), ("text", "Chuỗi", 75), ("file", "Tệp", 80),
            ("result", "Kết quả", 260), ("ms", "Xử lý", 75)])
        self._packets.tag_configure("error", foreground=_RED)
        self._packets.tag_configure("link", foreground=_BLUE)
        self._packets.bind("<<TreeviewSelect>>", self._show_detail)
        panes.add(logs, weight=3)

        detail = ttk.Frame(panes)
        detail.columnconfigure((0, 1), weight=1, uniform="d")
        detail.rowconfigure(1, weight=1)
        self._detail = []
        for column, title in enumerate(("Client gửi", "Server trả về")):
            ttk.Label(detail, text=title, font=("Segoe UI", 10, "bold")).grid(row=0, column=column, sticky="w")
            box = tk.Text(detail, height=8, font=("Consolas", 10), wrap="word", state="disabled", relief="solid", bd=1)
            box.grid(row=1, column=column, sticky="nsew", padx=(0, 6) if column == 0 else 0)
            self._detail.append(box)
        panes.add(detail, weight=2)

    def _table(self, parent: ttk.Frame, height: int, columns: list[tuple[str, str, int]]) -> ttk.Treeview:
        frame = ttk.Frame(parent)
        frame.pack(fill="both", expand=True)
        table = ttk.Treeview(frame, columns=[c[0] for c in columns], show="headings", height=height)
        for key, title, width in columns:
            table.heading(key, text=title, anchor="w")
            table.column(key, width=self._px(width), anchor="w")
        scroll = ttk.Scrollbar(frame, command=table.yview)
        table.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        table.pack(side="left", fill="both", expand=True)
        return table

    # ---------------- Bat / tat ----------------

    def _toggle_server(self) -> None:
        if self._server.running:
            self._server.stop()
            self._render_status()
        else:
            self._start()

    def _start(self) -> None:
        try:
            port = int(self._port.get())
            if not 1 <= port <= 65535:
                raise ValueError
        except ValueError:
            messagebox.showerror("FAMS Server", "Cổng phải là số từ 1 đến 65535.")
            return
        self._server.port = port
        try:
            self._server.start()
        except OSError as exc:
            messagebox.showerror("FAMS Server", f"Không mở được cổng {port}: {exc.strerror}\n\n"
                                                "Có thể một chương trình khác đang dùng cổng này.")
        else:
            self._on_start()
        self._render_status()

    def _close(self) -> None:
        self._server.stop()
        self.root.destroy()

    # ---------------- Cap nhat ----------------

    def _drain(self) -> None:
        changed = False
        while True:
            try:
                event = self._events.get_nowait()
            except queue.Empty:
                break
            changed = True
            if isinstance(event, PacketLog):
                self._add_log(event)
            elif isinstance(event, ConnectionLog):
                self._add_connection(event)
        if changed:
            self._render_clients()
        self.root.after(_REFRESH_MS, self._drain)

    def _render_status(self) -> None:
        running = self._server.running
        self._status.set("● ĐANG PHỤC VỤ" if running else "● ĐÃ DỪNG")
        self._status_label.configure(fg=_GREEN if running else _RED)
        self._toggle.configure(text="Dừng server" if running else "Khởi động")
        self._port_entry.configure(state="disabled" if running else "normal")
        host = self._server.host
        ip = host if host != "0.0.0.0" else (local_ipv4() or ["127.0.0.1"])[0]
        self._socket_text.set(f"Địa chỉ IP : {ip}\nSocket     : TCP {ip}:{self._server.port}"
                              + ("  (LISTEN)" if running else "  (chưa mở)"))
        self._render_clients()

    def _render_clients(self) -> None:
        rows = {str(c.id): (c.ip, c.port, c.login.email or "(chưa đăng nhập)", c.login.role or "—",
                            f"{c.connected_at:%H:%M:%S}", c.packets) for c in self._server.connections()}
        for gone in set(self._clients.get_children()) - rows.keys():
            self._clients.delete(gone)
        for key, values in rows.items():
            if self._clients.exists(key):
                self._clients.item(key, values=values)
            else:
                self._clients.insert("", "end", iid=key, values=values)
        self._count.set(f"Client đang kết nối: {len(rows)}")

    def _add_connection(self, log: ConnectionLog) -> None:
        self._insert("link", (f"{log.at:%H:%M:%S}", log.address, log.email or "—",
                              "▶ tiếp nhận kết nối" if log.opened else "■ đóng kết nối", "", "",
                              "accept(): socket và luồng riêng" if log.opened else _reason(log.reason), ""))

    def _add_log(self, log: PacketLog) -> None:
        row = self._insert("" if log.ok else "error", (
            f"{log.at:%H:%M:%S}", log.address, log.email or "—", log.command, _size(log.text_bytes),
            _size(log.file_bytes), log.summary, f"{log.elapsed_ms:.0f} ms"))
        self._logs[row] = log

    def _insert(self, tag: str, values: tuple) -> str:
        row = self._packets.insert("", 0, tags=(tag,) if tag else (), values=values)
        for old in self._packets.get_children()[_MAX_ROWS:]:
            self._packets.delete(old)
            self._logs.pop(old, None)
        return row

    def _show_detail(self, _event) -> None:
        selected = self._packets.selection()
        log = self._logs.get(selected[0]) if selected else None
        for box, content in zip(self._detail, (log.request, log.response) if log else ("", "")):
            box.configure(state="normal")
            box.delete("1.0", "end")
            box.insert("1.0", content)
            box.configure(state="disabled")
