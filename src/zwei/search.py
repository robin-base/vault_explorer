from zwei.models import Note
from zwei.vault import VaultService


class SearchService:
    """Service for searching notes in a vault."""

    def __init__(self, vault: VaultService):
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
