"""Compatibility alias for MOD-05."""
import sys
from importlib import import_module

sys.modules[__name__] = import_module("app.modules.m05_faces.services.antispoof_service")
