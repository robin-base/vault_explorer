from vault_explorer.models import Note
from vault_explorer.vault import VaultService


class SearchService:
    """Service for searching notes in a vault."""

    def __init__(self, vault: VaultService) -> None:
        """Initialize with vault service.

        Args:
            vault: VaultService instance to search
        """
        self.vault = vault

    def search_content(self, query: str, case_sensitive: bool = False) -> list[Note]:
        """Simple text search across all note content.

        Args:
            query: Text to search for
            case_sensitive: Whether search is case-sensitive

        Returns:
            List of notes containing the query
        """
        results = []

        if not case_sensitive:
            query = query.lower()

        for note in self.vault._notes_cache.values():
            search_text = note.content if case_sensitive else note.content.lower()

            if query in search_text:
                results.append(note)

        return results

    def search_by_tag(self, tag: str) -> list[Note]:
        """Find notes with tag in frontmatter or content (#tag).

        Args:
            tag: Tag to search for (with or without #)

        Returns:
            List of notes with the tag
        """
        results = []

        # Normalize tag (remove # if present)
        tag = tag.lstrip("#").lower()

        for note in self.vault._notes_cache.values():
            # Check frontmatter tags
            if "tags" in note.frontmatter:
                fm_tags = note.frontmatter["tags"]
                if isinstance(fm_tags, list):
                    if any(t.lower() == tag for t in fm_tags):
                        results.append(note)
                        continue
                elif isinstance(fm_tags, str):
                    if fm_tags.lower() == tag:
                        results.append(note)
                        continue

            # Check content for #tag
            if f"#{tag}" in note.content.lower():
                results.append(note)

        return results

    def search_by_title(self, query: str) -> list[Note]:
        """Find notes with matching titles (substring match).

        Args:
            query: Text to search for in titles

        Returns:
            List of notes with matching titles
        """
        results = []
        query_lower = query.lower()

        for note in self.vault._notes_cache.values():
            if query_lower in note.title.lower():
                results.append(note)

        return results
