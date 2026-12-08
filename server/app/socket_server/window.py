"""Cua so cua server: dia chi IP, cong phuc vu, client dang ket noi va nhat ky goi tin.

Luong cua client KHONG dung cham vao giao dien (Tkinter chi an toan trong luong chinh): chung bo tin
vao hang doi, cua so lay ra moi 150 ms.
"""
import ctypes
import queue
import re
import socket
import sys
import tkinter as tk
from collections.abc import Callable
from tkinter import font, messagebox, ttk

from app.socket_server.labels import MO_TA, VAI_TRO
from app.socket_server.server import ConnectionLog, PacketLog, SocketServer, local_ipv4

_REFRESH_MS = 150
_MAX_ROWS = 500

# Cung bang mau voi client (client/lib/core/theme.dart).
_BRAND, _BRAND_SOFT, _ON_BRAND = "#8E1B2E", "#F7E3E6", "#F1CDD3"
_PAGE, _CARD, _LINE, _STRIPE = "#F0F2F5", "#FFFFFF", "#DDE1E7", "#F8F9FB"
_TEXT, _MUTED = "#1F2430", "#6C7280"
_GREEN, _RED, _BLUE = "#15803D", "#B91C1C", "#1D4ED8"
_UI, _MONO = "Segoe UI", "Consolas"
_HINT = "Chọn một dòng trong nhật ký để xem nội dung gói tin."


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
        return "Gói tin không phải của FAMS"
    if reason.startswith("mat ket noi"):
        return "Mất kết nối với client"
    return {"server dung": "Server dừng"}.get(reason, "Client ngắt kết nối")


def _size(count: int) -> str:
    if count < 1024:
        return f"{count} B" if count else "—"
    return f"{count / 1024:.1f} KB" if count < 1024 * 1024 else f"{count / 1024 / 1024:.1f} MB"


class ServerWindow:
    def __init__(self, host: str, port: int, *, database: str,
                 on_start: Callable[[], None] = lambda: None):
        self._events: queue.SimpleQueue[PacketLog | ConnectionLog | None] = queue.SimpleQueue()
        self._server = SocketServer(host, port, on_change=lambda: self._events.put(None),
                                    on_packet=self._events.put, on_connection=self._events.put)
        self._on_start = on_start
        self._logs: dict[str, PacketLog] = {}
        self._inserted = self._handled = self._failed = self._received = 0

        _sharp_on_scaled_screens()
        self.root = tk.Tk()
        self.root.title("FAMS Server — máy chủ điểm danh (socket TCP)")
        self.root.configure(bg=_PAGE)
        self._scale = self.root.winfo_fpixels("1i") / 96
        self.root.geometry(f"{self._px(1280)}x{self._px(770)}")
        self.root.minsize(self._px(1100), self._px(640))
        self.root.protocol("WM_DELETE_WINDOW", self._close)
        self._port = tk.StringVar(value=str(port))
        self._styles()
        self._header()
        self._cards(database)
        self._body()
        self._render_status()
        self.root.after(_REFRESH_MS, self._drain)

    def _px(self, size: int) -> int:
        return round(size * self._scale)

    def run(self) -> None:
        self._start()
        self.root.mainloop()

    # ---------------- Giao dien ----------------

    def _styles(self) -> None:
        style = ttk.Style()
        style.theme_use("clam")      # theme mac dinh cua Windows khong cho doi mau tieu de bang
        row = font.Font(family=_UI, size=10).metrics("linespace") + self._px(6)
        style.configure("Treeview", font=(_UI, 10), rowheight=row, background=_CARD, fieldbackground=_CARD,
                        foreground=_TEXT, borderwidth=0)
        style.layout("Treeview", [("Treeview.treearea", {"sticky": "nswe"})])
        style.map("Treeview", background=[("selected", _BRAND_SOFT)], foreground=[("selected", _BRAND)])
        style.configure("Treeview.Heading", font=(_UI, 9, "bold"), background=_STRIPE, foreground=_MUTED,
                        relief="flat", padding=(self._px(4), self._px(5)))
        style.map("Treeview.Heading", background=[("active", _STRIPE)])
        style.configure("TPanedwindow", background=_PAGE)
        # Thanh cuon manh, khong nut mui ten.
        style.layout("Vertical.TScrollbar", [("Vertical.Scrollbar.trough", {"sticky": "ns", "children": [
            ("Vertical.Scrollbar.thumb", {"expand": True, "sticky": "nswe"})]})])
        style.configure("Vertical.TScrollbar", background="#C3C8D1", troughcolor=_CARD, bordercolor=_CARD,
                        lightcolor="#C3C8D1", darkcolor="#C3C8D1", gripcount=0, arrowsize=self._px(9))
        style.map("Vertical.TScrollbar", **{part: [("disabled", _CARD)] for part in (     # vua du cho thi an di
            "background", "bordercolor", "lightcolor", "darkcolor")})

    def _header(self) -> None:
        bar = tk.Frame(self.root, bg=_BRAND, padx=self._px(18), pady=self._px(12))
        bar.pack(fill="x")
        tk.Label(bar, text="FA", font=(_UI, 15, "bold"), bg=_CARD, fg=_BRAND, padx=self._px(8),
                 pady=self._px(4)).pack(side="left")
        names = tk.Frame(bar, bg=_BRAND)
        names.pack(side="left", padx=self._px(12))
        tk.Label(names, text="FAMS Server", font=(_UI, 15, "bold"), bg=_BRAND, fg=_CARD).pack(anchor="w")
        tk.Label(names, text="Máy chủ điểm danh khuôn mặt · giao tiếp với client qua socket TCP", font=(_UI, 9),
                 bg=_BRAND, fg=_ON_BRAND).pack(anchor="w")

        self._toggle = tk.Button(bar, command=self._toggle_server, font=(_UI, 10, "bold"), width=12, bg=_CARD,
                                 fg=_BRAND, activebackground=_BRAND_SOFT, activeforeground=_BRAND, relief="flat",
                                 bd=0, pady=self._px(5), cursor="hand2")
        self._toggle.pack(side="right")
        self._port_entry = tk.Entry(bar, textvariable=self._port, width=7, font=(_UI, 11), justify="center",
                                    relief="flat", disabledbackground=_ON_BRAND, disabledforeground=_BRAND)
        self._port_entry.pack(side="right", padx=self._px(12), ipady=self._px(4))
        tk.Label(bar, text="Cổng", font=(_UI, 10), bg=_BRAND, fg=_ON_BRAND).pack(side="right")
        self._status = tk.Label(bar, font=(_UI, 11, "bold"), fg=_CARD, padx=self._px(14), pady=self._px(5))
        self._status.pack(side="right", padx=self._px(24))

    def _cards(self, database: str) -> None:
        row = tk.Frame(self.root, bg=_PAGE)
        row.pack(fill="x", padx=self._px(14), pady=(self._px(14), self._px(4)))
        kind, _, where = database.partition(" ")
        self._ip = self._card(row, 0, 5, "ĐỊA CHỈ IP SERVER", f"Tên máy: {socket.gethostname()}", _BRAND)
        self._socket = self._card(row, 1, 7, "SOCKET PHỤC VỤ (TCP)", "", _BRAND)
        self._clients_card = self._card(row, 2, 4, "CLIENT KẾT NỐI", "Mỗi client một luồng")
        self._packets_card = self._card(row, 3, 4, "GÓI TIN ĐÃ XỬ LÝ", "")
        self._card(row, 4, 5, "CƠ SỞ DỮ LIỆU", where)[0].set(kind)
        others = local_ipv4()[1:] if self._server.host == "0.0.0.0" else []
        if others:
            tk.Label(self.root, text=f"IP khác của máy (card ảo, Docker…): {', '.join(others)}", font=(_UI, 9),
                     bg=_PAGE, fg=_MUTED).pack(anchor="w", padx=self._px(16))

    def _card(self, parent: tk.Frame, column: int, weight: int, title: str, note: str,
              color: str = _TEXT) -> tuple[tk.StringVar, tk.StringVar]:
        """The so lieu: tieu de nho, gia tri lon, ghi chu. Tra ve (gia tri, ghi chu) de cap nhat."""
        parent.columnconfigure(column, weight=weight, uniform="card")
        card = tk.Frame(parent, bg=_CARD, highlightbackground=_LINE, highlightthickness=1, padx=self._px(14),
                        pady=self._px(9))
        card.grid(row=0, column=column, sticky="nsew", padx=(0 if column == 0 else self._px(10), 0))
        value, small = tk.StringVar(), tk.StringVar(value=note)
        for text, style, shade in ((None, (_UI, 8, "bold"), _MUTED), (value, (_UI, 18, "bold"), color),
                                   (small, (_UI, 9), _MUTED)):
            label = tk.Label(card, font=style, bg=_CARD, fg=shade, anchor="w", padx=0, width=1)
            label.configure(textvariable=text) if text else label.configure(text=title)
            label.pack(fill="x")     # width=1 + fill: thieu cho thi cat ben phai, khong day cac the khac
        return value, small

    def _body(self) -> None:
        panes = ttk.PanedWindow(self.root, orient="vertical")
        panes.pack(fill="both", expand=True, padx=self._px(14), pady=(self._px(8), self._px(14)))

        clients = self._section(panes, "Client đang kết nối", 0)
        self._clients = self._table(clients, 3, [
            ("ip", "IP client", 150, False), ("port", "Cổng client", 100, False),
            ("user", "Tài khoản đăng nhập", 240, True), ("role", "Vai trò", 140, True),
            ("since", "Kết nối lúc", 110, False), ("packets", "Số gói tin", 90, False)])

        logs = self._section(panes, "Nhật ký gói tin", 4, button=("Xóa nhật ký", self._clear_logs))
        self._packets = self._table(logs, 7, [
            ("at", "Giờ", 70, False), ("client", "Client", 160, False), ("user", "Tài khoản", 165, False),
            ("command", "Lệnh", 205, False), ("about", "Chức năng", 190, True), ("text", "Chuỗi", 62, False),
            ("file", "Tệp", 74, False), ("result", "Kết quả", 60, True), ("ms", "Xử lý", 66, False)])
        self._packets.tag_configure("stripe", background=_STRIPE)
        self._packets.tag_configure("error", foreground=_RED)
        self._packets.tag_configure("link", foreground=_BLUE)
        self._packets.bind("<<TreeviewSelect>>", self._show_detail)

        detail = tk.Frame(panes, bg=_PAGE)
        detail.columnconfigure((0, 1), weight=1, uniform="d")
        detail.rowconfigure(0, weight=1)
        self._detail = []
        for column, title in enumerate(("Client gửi  →", "←  Server trả về")):
            card = tk.Frame(detail, bg=_CARD, highlightbackground=_LINE, highlightthickness=1)
            card.grid(row=0, column=column, sticky="nsew", padx=(0, self._px(5)) if column == 0 else (self._px(5), 0))
            tk.Label(card, text=title, font=(_UI, 10, "bold"), bg=_CARD, fg=_TEXT).pack(
                anchor="w", padx=self._px(12), pady=(self._px(6), 0))
            box = tk.Text(card, height=8, font=(_MONO, 10), wrap="word", state="disabled", relief="flat", bd=0,
                          bg=_CARD, fg=_TEXT, padx=self._px(12), pady=self._px(4))
            box.tag_configure("key", foreground=_BRAND)
            box.tag_configure("hint", foreground=_MUTED, font=(_UI, 10))
            self._scroll(card, box).pack(side="right", fill="y")
            box.pack(fill="both", expand=True)
            self._detail.append(box)
        panes.add(detail, weight=4)
        self._show_detail()

    def _section(self, panes: ttk.PanedWindow, title: str, weight: int,
                 button: tuple[str, Callable[[], None]] | None = None) -> tk.Frame:
        outer = tk.Frame(panes, bg=_PAGE)
        card = tk.Frame(outer, bg=_CARD, highlightbackground=_LINE, highlightthickness=1)
        card.pack(fill="both", expand=True, pady=(0, self._px(6)))
        head = tk.Frame(card, bg=_CARD)
        head.pack(fill="x", padx=self._px(12), pady=self._px(6))
        tk.Label(head, text=title, font=(_UI, 11, "bold"), bg=_CARD, fg=_TEXT).pack(side="left")
        if button:
            tk.Button(head, text=button[0], command=button[1], font=(_UI, 9), bg=_CARD, fg=_BRAND, relief="flat", bd=0,
                      activebackground=_BRAND_SOFT, activeforeground=_BRAND, cursor="hand2").pack(side="right")
        panes.add(outer, weight=weight)
        return card

    def _table(self, parent: tk.Frame, height: int, columns: list[tuple[str, str, int, bool]]) -> ttk.Treeview:
        """columns: (khoa, tieu de, do rong, co gian theo cua so khong)"""
        frame = tk.Frame(parent, bg=_CARD)
        frame.pack(fill="both", expand=True, padx=(self._px(8), 1), pady=(0, self._px(4)))
        table = ttk.Treeview(frame, columns=[c[0] for c in columns], show="headings", height=height)
        for key, title, width, stretch in columns:
            table.heading(key, text=title, anchor="w")
            table.column(key, width=self._px(width), minwidth=self._px(50), anchor="w", stretch=stretch)
        self._scroll(frame, table).pack(side="right", fill="y")
        table.pack(side="left", fill="both", expand=True)
        return table

    @staticmethod
    def _scroll(parent: tk.Frame, view: ttk.Treeview | tk.Text) -> ttk.Scrollbar:
        bar = ttk.Scrollbar(parent, command=view.yview)
        view.configure(yscrollcommand=bar.set)
        return bar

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
            self._render_counts()
        self.root.after(_REFRESH_MS, self._drain)

    def _render_status(self) -> None:
        running = self._server.running
        self._status.configure(text="●  ĐANG PHỤC VỤ" if running else "■  ĐÃ DỪNG", bg=_GREEN if running else _MUTED)
        self._toggle.configure(text="Dừng server" if running else "Khởi động")
        self._port_entry.configure(state="disabled" if running else "normal")
        host = self._server.host
        ip = host if host != "0.0.0.0" else (local_ipv4() or ["127.0.0.1"])[0]
        self._ip[0].set(ip)
        self._socket[0].set(f"{ip}:{self._server.port}")
        self._socket[1].set("LISTEN – đang chờ client kết nối" if running else "Chưa mở")
        self._render_clients()
        self._render_counts()

    def _render_counts(self) -> None:
        self._packets_card[0].set(f"{self._handled:,}".replace(",", "."))
        self._packets_card[1].set(f"{_size(self._received)} · {self._failed} bị từ chối")

    def _render_clients(self) -> None:
        rows = {str(c.id): (c.ip, c.port, c.login.email or "(chưa đăng nhập)", VAI_TRO.get(c.login.role, "—"),
                            f"{c.connected_at:%H:%M:%S}", c.packets) for c in self._server.connections()}
        for gone in set(self._clients.get_children()) - rows.keys():
            self._clients.delete(gone)
        for key, values in rows.items():
            if self._clients.exists(key):
                self._clients.item(key, values=values)
            else:
                self._clients.insert("", "end", iid=key, values=values)
        self._clients_card[0].set(str(len(rows)))

    def _add_connection(self, log: ConnectionLog) -> None:
        self._insert("link", (f"{log.at:%H:%M:%S}", log.address, log.email or "—",
                              "▶ accept()" if log.opened else "■ close()",
                              "Tiếp nhận kết nối, tạo luồng riêng" if log.opened else _reason(log.reason),
                              "", "", "", ""))

    def _add_log(self, log: PacketLog) -> None:
        self._handled += 1
        self._failed += not log.ok
        self._received += log.text_bytes + log.file_bytes
        row = self._insert("" if log.ok else "error", (
            f"{log.at:%H:%M:%S}", log.address, log.email or "—", log.command, MO_TA.get(log.command, "Lệnh không có"),
            _size(log.text_bytes), _size(log.file_bytes), log.summary, f"{log.elapsed_ms:.0f} ms"))
        self._logs[row] = log

    def _insert(self, tag: str, values: tuple) -> str:
        self._inserted += 1
        tags = [t for t in (tag, "stripe" if self._inserted % 2 else "") if t]
        row = self._packets.insert("", 0, tags=tags, values=values)
        for old in self._packets.get_children()[_MAX_ROWS:]:
            self._packets.delete(old)
            self._logs.pop(old, None)
        return row

    def _clear_logs(self) -> None:
        self._packets.delete(*self._packets.get_children())
        self._logs.clear()
        self._show_detail()

    def _show_detail(self, _event=None) -> None:
        selected = self._packets.selection()
        log = self._logs.get(selected[0]) if selected else None
        for box, content in zip(self._detail, (log.request, log.response) if log else (_HINT, _HINT)):
            box.configure(state="normal")
            box.delete("1.0", "end")
            box.insert("1.0", content, () if log else ("hint",))
            if log:
                for match in re.finditer(r'"[^"\n]*"(?=:)', content):
                    box.tag_add("key", f"1.0+{match.start()}c", f"1.0+{match.end()}c")
            box.configure(state="disabled")
