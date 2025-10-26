from pathlib import Path
from typing import Optional

import frontmatter

from vault_explorer.models import Link, LinkType, Note
from vault_explorer.parser import LinkParser


class VaultService:
    """Service for loading and managing notes in an Obsidian vault."""

    def __init__(self, vault_path: Path) -> None:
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
        with open(note_path, "r", encoding="utf-8") as f:
            file_content = f.read()

        # Parse frontmatter
        post = frontmatter.loads(file_content)

        # Calculate frontmatter lines for offset
        if post.metadata:
            fm_end = file_content.find("---", 3) + 4
            frontmatter_lines = file_content[:fm_end].count("\n")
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
            links=tuple(links),
        )

        # Cache it
        self._notes_cache[title] = note

        return note

    def get_all_notes(self) -> list[Note]:
        """Recursively find and load all .md files in vault.

        Returns:
            List of all Note objects in the vault
        """
        notes = []

        # Find all .md files recursively
        for md_file in self.vault_path.rglob("*.md"):
            note = self.load_note(md_file)
            notes.append(note)

        return notes

    def get_note_by_title(self, title: str) -> Optional[Note]:
        """Find note by title (case-insensitive, without .md extension).

        Args:
            title: Note title to search for

        Returns:
            Note if found, None otherwise
        """
        title_lower = title.lower()

        # Check cache first
        for cached_title, note in self._notes_cache.items():
            if cached_title.lower() == title_lower:
                return note

        # Not in cache - search filesystem
        for md_file in self.vault_path.rglob("*.md"):
            if md_file.stem.lower() == title_lower:
                return self.load_note(md_file)

        return None

    def resolve_link(self, link: Link, source_note: Note) -> Optional[Path]:
        """Resolve link target to actual file path.

        Args:
            link: Link to resolve
            source_note: Note containing the link

        Returns:
            Absolute path to target file if found, None otherwise
        """
        if link.link_type in (LinkType.WIKILINK, LinkType.EMBED):
            # WikiLinks are resolved by title search
            target_note = self.get_note_by_title(link.target)
            return target_note.path if target_note else None

        elif link.link_type == LinkType.MARKDOWN:
            # Markdown links are relative paths
            target_path = source_note.path.parent / link.target

            # Normalize path
            try:
                target_path = target_path.resolve()
                # Check if it's within vault and exists
                if self.vault_path in target_path.parents and target_path.exists():
                    return target_path
            except (OSError, RuntimeError):
                pass

            return None

        return None

    def calculate_backlinks(self) -> dict[str, list[Link]]:
        """Build backlink index for all notes.

        Returns:
            Dictionary mapping note titles to lists of links pointing to them
        """
        backlinks: dict[str, list[Link]] = {}

        # Iterate through all cached notes (create list snapshot to avoid RuntimeError)
        for source_note in list(self._notes_cache.values()):
            for link in source_note.links:
                # Resolve link to find target
                target_path = self.resolve_link(link, source_note)

                if target_path:
                    # Get target title
                    target_title = target_path.stem

                    # Add to backlinks
                    if target_title not in backlinks:
                        backlinks[target_title] = []
                    backlinks[target_title].append(link)

        return backlinks

    def get_connected_notes(
        self,
        anchor_note: Note,
        depth: int = 2,
        include_backlinks: bool = True,
    ) -> list[Note]:
        """Traverse links/backlinks from anchor note up to specified depth.

        Args:
            anchor_note: Starting note for traversal
            depth: How many levels deep to traverse
            include_backlinks: Whether to follow backlinks (notes linking TO this one)

        Returns:
            List of connected notes (excluding anchor itself)
        """
        visited = {anchor_note.path}
        connected = []

        # BFS traversal
        current_level = [anchor_note]

        for _ in range(depth):
            next_level = []

            for note in current_level:
                # Follow outgoing links
                for link in note.links:
                    target_path = self.resolve_link(link, note)

                    if target_path and target_path not in visited:
                        visited.add(target_path)
                        target_note = self.load_note(target_path)
                        connected.append(target_note)
                        next_level.append(target_note)

                # Follow backlinks if enabled
                if include_backlinks:
                    # Calculate backlinks for all notes (use list to avoid dict modification issues)
                    backlinks = self.calculate_backlinks()

                    # Find notes that link to current note
                    if note.title in backlinks:
                        # Create a snapshot of cached notes to avoid RuntimeError
                        cached_notes = list(self._notes_cache.values())
                        for backlink in backlinks[note.title]:
                            # Find source note of this backlink
                            for potential_source in cached_notes:
                                if backlink in potential_source.links:
                                    if potential_source.path not in visited:
                                        visited.add(potential_source.path)
                                        connected.append(potential_source)
                                        next_level.append(potential_source)
                                    break

            current_level = next_level

            if not current_level:
                break

        return connected
