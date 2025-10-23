from pathlib import Path
from typing import Optional
import frontmatter

from zwei.models import Note
from zwei.parser import LinkParser


class VaultService:
    """Service for loading and managing notes in an Obsidian vault."""

    def __init__(self, vault_path: Path):
        """Initialize service for given vault directory.

        Args:
            vault_path: Path to the vault root directory
        """
        self.vault_path = Path(vault_path)
        self.parser = LinkParser()
        self._notes_cache: dict[str, Note] = {}

    def load_note(self, note_path: Path) -> Note:
        """Load a single note, parse frontmatter and links.

        Args:
            note_path: Path to the .md file

        Returns:
            Note object with parsed content and links
        """
        note_path = Path(note_path)

        # Read file
        with open(note_path, 'r', encoding='utf-8') as f:
            file_content = f.read()

        # Parse frontmatter
        post = frontmatter.loads(file_content)

        # Calculate frontmatter lines for offset
        if post.metadata:
            fm_end = file_content.find('---', 3) + 4
            frontmatter_lines = file_content[:fm_end].count('\n')
        else:
            frontmatter_lines = 0

        # Parse links
        links = self.parser.parse_links(post.content, frontmatter_lines)

        # Get title from filename
        title = note_path.stem

        note = Note(
            path=note_path,
            title=title,
            content=post.content,
            frontmatter=post.metadata,
            links=tuple(links)
        )

        # Cache it
        self._notes_cache[title] = note

        return note
