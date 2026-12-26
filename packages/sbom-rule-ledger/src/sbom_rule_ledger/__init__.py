"""Offline license inventory. No legal assessment or network access."""
from .core import analyze, parse_json, InputError
__all__ = ["analyze", "parse_json", "InputError"]
