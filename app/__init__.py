"""Plug-and-Play RAG System - Database-Driven Context Generation

A production-ready RAG platform that connects to your existing databases
(PostgreSQL, MongoDB) and uses them as context sources for AI Q&A.
"""

__version__ = "1.0.0"
__author__ = "RAG System Team"
__description__ = "Database-driven RAG platform for custom Q&A systems"

from .main import app
from .config import settings
from .constants import VERSION, PACKAGE_NAME, DESCRIPTION

__all__ = ["app", "settings", "VERSION", "PACKAGE_NAME", "DESCRIPTION"]