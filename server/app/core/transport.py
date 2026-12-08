"""Kieu du lieu chung giua lop giao tiep va nghiep vu - nghiep vu khong biet goi tin di bang gi.

  Caller        nguoi goi: dia chi IP (client.host) va token cua phien (state.token_payload)
  IncomingFile  tep client gui len: ten tep + noi dung (await tep.read())
  ReceivedFile  tep da nhan du qua socket (nam san trong bo nho)
"""
from dataclasses import dataclass
from typing import Any, Protocol


class Caller(Protocol):
    client: Any   # co thuoc tinh host = dia chi IP
    state: Any    # co thuoc tinh token_payload = noi dung access token


class IncomingFile(Protocol):
    filename: str | None

    async def read(self) -> bytes: ...


@dataclass
class ReceivedFile:
    filename: str
    content: bytes

    async def read(self) -> bytes:
        return self.content
