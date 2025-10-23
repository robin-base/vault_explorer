"""Zwei - Library for interacting with Obsidian vaults."""

from zwei.models import Link, LinkType, Note
from zwei.parser import LinkParser

__all__ = ["Link", "LinkType", "Note", "LinkParser"]
