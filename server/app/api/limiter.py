"""Gioi han tan suat theo IP cho cac endpoint HTTP (ban cu)."""
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
