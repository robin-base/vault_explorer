from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Optional


class LinkType(Enum):
    """Types of links found in Obsidian notes."""

    WIKILINK = "wikilink"
    MARKDOWN = "markdown"
    EMBED = "embed"
    SECTION = "section"


@dataclass(frozen=True)
class Link:
    """Represents a link found in an Obsidian note.

    Attributes:
        link_type: Type of link (WikiLink, markdown, embed, etc.)
        target: Target note name or path
        display_text: Optional display text for the link
        section: Optional section/heading reference
        line_number: Line number where link appears (1-indexed)
        raw_text: Original markdown text of the link
    """

    link_type: LinkType
    target: str
    display_text: Optional[str]
    section: Optional[str]
    line_number: int
    raw_text: str


@dataclass(frozen=True)
class Note:
    """Represents an Obsidian note.

    Attributes:
        path: Absolute path to the .md file
        title: Note title (filename without .md extension)
        content: Raw markdown content (excluding frontmatter)
        frontmatter: Parsed YAML frontmatter as dict
        links: Tuple of all outgoing links (immutable)
    """

    path: Path
    title: str
    content: str
    frontmatter: dict
    links: tuple[Link, ...]
