# Obsidian Vault Library Design

**Date:** 2025-10-23
**Status:** Approved

## Overview

Build a foundational Python library (`zwei`) for interacting with Obsidian vaults. This MVP provides core data models and services for reading notes, parsing links, and searching vault content. Future work will build link suggestion and auto-editing features on top of this foundation.

## Goals

**Primary Goal:** Create reusable classes and functions for vault operations that can later be used in Claude Code skills and link suggestion features.

**MVP Deliverables:**
- Core data models (Note, Link)
- Service layer (VaultService, LinkParser, SearchService)
- Small test vault for unit tests
- Basic link resolution and backlink calculation
- Simple text search

## Requirements

**Must Have:**
- Generic vault support (not specific to one vault structure)
- Support all Obsidian link formats:
  - WikiLinks: `[[Note Name]]`, `[[Note|Display Text]]`
  - Markdown links: `[text](note.md)`
  - Embeds: `![[Note]]`
  - Section links: `[[Note#Heading]]`, `[[#Heading]]`
- Parse and preserve YAML frontmatter
- Python implementation with modern tooling (uv, pytest, ruff)
- Include test vault in repository

**Explicitly Out of Scope for MVP:**
- Link suggestion algorithm
- Automatic note editing/link insertion
- Claude Code skills integration
- Performance optimization for large vaults
- Advanced caching strategies

## Architecture

### Approach: Hybrid Dataclasses + Service Layer

**Core Pattern:**
- Immutable dataclasses for data (Note, Link)
- Separate service classes for operations (VaultService, LinkParser, SearchService)
- Clean separation of data and behavior
- Easy to test, mock, and extend

### Project Structure

```
zwei/
├── pyproject.toml              # uv project config
├── src/
│   └── zwei/
│       ├── __init__.py
│       ├── models.py           # Dataclasses for Note, Link
│       ├── vault.py            # VaultService
│       ├── parser.py           # LinkParser
│       └── search.py           # SearchService
├── tests/
│   ├── test_vault/             # Sample Obsidian vault
│   │   ├── Daily Notes/
│   │   │   ├── 2024-01-01.md
│   │   │   └── 2024-01-02.md
│   │   ├── Projects/
│   │   │   ├── Project Alpha.md
│   │   │   └── Project Beta.md
│   │   ├── Index.md
│   │   ├── Orphan.md
│   │   └── Special [[Brackets]].md
│   ├── test_models.py
│   ├── test_vault.py
│   ├── test_parser.py
│   └── test_search.py
└── README.md
```

## Data Models

### Link (dataclass)

```python
from dataclasses import dataclass
from enum import Enum
from typing import Optional

class LinkType(Enum):
    WIKILINK = "wikilink"      # [[Note]]
    MARKDOWN = "markdown"       # [text](note.md)
    EMBED = "embed"             # ![[Note]]
    SECTION = "section"         # [[Note#Heading]]

@dataclass(frozen=True)
class Link:
    link_type: LinkType
    target: str                 # Note name or path
    display_text: Optional[str] # For [[Note|Display]] or [Display](note.md)
    section: Optional[str]      # For [[Note#Heading]]
    line_number: int            # Where in source file (1-indexed)
    raw_text: str               # Original markdown text
```

**Design Notes:**
- `frozen=True` makes links immutable
- `line_number` enables precise editing in future
- `raw_text` preserves original format for round-tripping

### Note (dataclass)

```python
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

@dataclass(frozen=True)
class Note:
    path: Path                  # Absolute path to .md file
    title: str                  # Note title (filename without .md)
    content: str                # Raw markdown content (without frontmatter)
    frontmatter: dict           # Parsed YAML frontmatter
    links: tuple[Link, ...]     # All outgoing links (tuple for immutability)
```

**Design Notes:**
- `path` is absolute for unambiguous file operations
- `title` derived from filename (Obsidian convention)
- `content` excludes frontmatter for easier processing
- `frontmatter` as dict allows flexible metadata access
- Backlinks calculated by VaultService, not stored in Note

## Service Layer

### VaultService

Main entry point for vault operations.

```python
class VaultService:
    def __init__(self, vault_path: Path):
        """Initialize service for given vault directory"""

    def load_note(self, note_path: Path) -> Note:
        """Load a single note, parse frontmatter and links"""

    def get_all_notes(self) -> list[Note]:
        """Recursively find and load all .md files in vault"""

    def get_note_by_title(self, title: str) -> Optional[Note]:
        """Find note by title (case-insensitive, without .md extension)"""

    def calculate_backlinks(self) -> dict[str, list[Link]]:
        """Build backlink index: note_title -> list of links pointing to it"""

    def resolve_link(self, link: Link, source_note: Note) -> Optional[Path]:
        """Resolve link target to actual file path, return None if not found"""
```

**Key Behaviors:**
- Lazy loading: notes loaded on demand
- Simple in-memory cache (`dict[str, Note]`) to avoid re-parsing
- Case-insensitive title matching (Obsidian convention)
- Backlinks calculated across entire vault, cached result

### LinkParser

Extracts links from markdown content.

```python
class LinkParser:
    def parse_links(self, content: str, frontmatter_lines: int = 0) -> list[Link]:
        """Extract all links from markdown content

        Args:
            content: Markdown text to parse
            frontmatter_lines: Number of lines occupied by frontmatter (for line number offset)
        """

    def _parse_wikilinks(self, content: str) -> list[Link]:
        """Find [[Note]] and [[Note|Display Text]]"""

    def _parse_embeds(self, content: str) -> list[Link]:
        """Find ![[Note]] and ![[Note|Display]]"""

    def _parse_markdown_links(self, content: str) -> list[Link]:
        """Find [text](note.md) using markdown AST"""

    def _parse_section_links(self, content: str) -> list[Link]:
        """Find [[Note#Heading]] and [[#Heading]]"""
```

**Parsing Strategy:**
- Use `markdown-it-py` for markdown AST (handles code blocks, nested structures)
- Use `python-frontmatter` for YAML frontmatter
- Custom regex for WikiLinks (not standard markdown)
- Combine AST links with WikiLink extraction
- Filter out links inside code blocks/inline code
- Track line numbers for each link

### SearchService

Basic search functionality (expandable later).

```python
class SearchService:
    def __init__(self, vault: VaultService):
        """Initialize with vault service"""

    def search_content(self, query: str, case_sensitive: bool = False) -> list[Note]:
        """Simple text search across all note content"""

    def search_by_tag(self, tag: str) -> list[Note]:
        """Find notes with tag in frontmatter or content (#tag)"""

    def search_by_title(self, query: str) -> list[Note]:
        """Find notes with matching titles (fuzzy or exact)"""
```

## Dependencies

**Core Dependencies:**
```toml
[project]
name = "zwei"
version = "0.1.0"
requires-python = ">=3.11"
dependencies = [
    "markdown-it-py>=3.0.0",
    "python-frontmatter>=1.0.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=7.0.0",
    "ruff>=0.1.0",
]
```

**Rationale:**
- `markdown-it-py`: Robust markdown parsing, AST for link extraction
- `python-frontmatter`: Battle-tested YAML frontmatter handling
- `pytest`: Standard Python testing
- `ruff`: Fast linting and formatting

## Link Resolution Logic

**WikiLinks** `[[Note Name]]`:
1. Extract "Note Name" from brackets
2. Search vault for file matching "Note Name.md" (case-insensitive)
3. Handle spaces and special characters in filenames
4. Return `None` if not found (broken link)

**Markdown Links** `[text](../path/note.md)`:
1. Parse relative path from link
2. Resolve relative to source note's directory
3. Check if resolved path exists in vault
4. Return absolute path or `None`

**Section Links** `[[Note#Heading]]`:
1. Resolve "Note" part as WikiLink
2. Store "Heading" in `Link.section` field
3. Validation of heading existence deferred to future work

**Embeds** `![[Note]]`:
1. Same resolution as WikiLinks
2. `link_type = EMBED` distinguishes from regular links

## Error Handling

**Custom Exceptions:**
```python
class VaultError(Exception):
    """Base exception for vault operations"""

class NoteNotFoundError(VaultError):
    """Note doesn't exist at specified path"""

class InvalidLinkError(VaultError):
    """Malformed link syntax"""

class ParseError(VaultError):
    """Failed to parse markdown or frontmatter"""
```

**Graceful Degradation:**
- Malformed frontmatter → log warning, return empty dict
- Broken link target → Link created, resolution returns `None`
- Markdown parse failure → fall back to plain text, extract what possible
- Missing notes during backlink calculation → skip, log warning

**Philosophy:** Be permissive in reading, strict in writing (future work).

## Testing Strategy

### Test Vault Structure

Small, curated vault with common patterns and edge cases:

```
tests/test_vault/
├── Daily Notes/
│   ├── 2024-01-01.md          # Frontmatter, date-based
│   └── 2024-01-02.md          # Links to other daily note
├── Projects/
│   ├── Project Alpha.md        # WikiLinks to Index, other projects
│   └── Project Beta.md         # Has embeds ![[...]]
├── Index.md                    # Hub note with many outgoing links
├── Orphan.md                   # No links in or out
└── Special [[Brackets]].md     # Edge case: brackets in filename
```

### Test Coverage

- `test_models.py`: Dataclass creation, immutability, validation
- `test_parser.py`:
  - All link types extracted correctly
  - Frontmatter parsing
  - Edge cases (brackets in filenames, code blocks, nested links)
- `test_vault.py`:
  - Loading notes
  - Backlink calculation
  - Link resolution (broken links, relative paths)
  - Case-insensitive title matching
- `test_search.py`:
  - Content search
  - Tag search
  - Title search

### Future: Large Test Vault

For performance and stress testing when building link suggestion:
- Generate synthetic vault with hundreds/thousands of notes
- Or use anonymized subset of real vault
- Test complex link graphs, orphaned clusters
- Performance benchmarks for large vaults

## Future Extensions

**Design decisions that support future work:**

1. **Link Suggestion Engine** (`zwei/suggestions.py`):
   - Can import Note/Link models
   - Use VaultService to load vault data
   - Semantic similarity, keyword matching, etc.

2. **Note Editor** (`zwei/editor.py`):
   - Insert links at specific positions using `Link.line_number`
   - Preserve frontmatter using existing parser
   - Round-trip: parse → modify → write

3. **Claude Code Skills** (separate `skills/` directory):
   - Import and use `zwei` library
   - Skills like `/vault-suggest-links`, `/vault-search`
   - Integrate with Claude Code workflows

4. **Performance Optimization**:
   - Async I/O for large vaults
   - Persistent cache (SQLite, pickle)
   - Incremental updates (watch filesystem)

5. **Advanced Link Features**:
   - Validate section/heading links
   - Image/attachment embeds
   - Block references (Obsidian `^block-id`)

## Implementation Notes

**Development Workflow:**
1. Set up project structure with `uv init`
2. Implement data models (`models.py`)
3. Implement LinkParser with tests
4. Implement VaultService with tests
5. Create test vault
6. Implement SearchService
7. Integration tests across services

**Code Quality:**
- Use `ruff` for linting and formatting
- Type hints throughout (leverage Python 3.11+ features)
- Docstrings for public APIs
- 80%+ test coverage target

**Git Strategy:**
- Feature branch for implementation
- Commit after each major component (models, parser, vault service)
- PR with full test suite passing
