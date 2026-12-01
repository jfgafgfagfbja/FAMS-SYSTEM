"""Compatibility alias for MOD-04 callers outside the module."""
import sys
from importlib import import_module

sys.modules[__name__] = import_module("app.modules.m04_learners.repositories.student_repository")
