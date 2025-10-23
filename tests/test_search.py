from pathlib import Path
from zwei.vault import VaultService
from zwei.search import SearchService


def test_search_content():
    vault_path = Path(__file__).parent / "test_vault"
    vault = VaultService(vault_path)
    vault.get_all_notes()

    search = SearchService(vault)
    results = search.search_content("project")

    assert len(results) > 0
    titles = [n.title for n in results]
    assert "Project Alpha" in titles
    assert "Project Beta" in titles


def test_search_case_sensitive():
    vault_path = Path(__file__).parent / "test_vault"
    vault = VaultService(vault_path)
    vault.get_all_notes()

    search = SearchService(vault)

    # Case insensitive (default)
    results = search.search_content("PROJECT")
    assert len(results) > 0

    # Case sensitive
    results_sensitive = search.search_content("PROJECT", case_sensitive=True)
    assert len(results_sensitive) == 0  # No uppercase PROJECT in content
