"""Integration tests demonstrating full library usage."""

from pathlib import Path

from vault_explorer import SearchService, VaultService


def test_full_workflow():
    """Test complete workflow: load vault, search, resolve links, calculate backlinks."""
    # Setup
    vault_path = Path(__file__).parent / "test_vault"
    vault = VaultService(vault_path)
    search = SearchService(vault)

    # Load all notes
    all_notes = vault.get_all_notes()
    assert len(all_notes) == 6

    # Search for content
    project_notes = search.search_content("project")
    assert len(project_notes) >= 2

    # Get specific note
    index = vault.get_note_by_title("Index")
    assert index is not None
    assert len(index.links) > 0

    # Resolve links
    for link in index.links:
        resolved = vault.resolve_link(link, index)
        if link.target in ["Project Alpha", "Project Beta"]:
            assert resolved is not None
            assert resolved.exists()

    # Calculate backlinks
    backlinks = vault.calculate_backlinks()
    assert "Project Alpha" in backlinks
    assert len(backlinks["Project Alpha"]) >= 2

    # Search by tag
    project_tagged = search.search_by_tag("project")
    assert len(project_tagged) == 2


def test_note_relationships():
    """Test understanding relationships between notes."""
    vault_path = Path(__file__).parent / "test_vault"
    vault = VaultService(vault_path)
    vault.get_all_notes()

    # Load daily notes
    day1 = vault.get_note_by_title("2024-01-01")
    day2 = vault.get_note_by_title("2024-01-02")

    # Verify they link to each other
    day1_targets = [link.target for link in day1.links]
    day2_targets = [link.target for link in day2.links]

    assert "2024-01-02" in day1_targets
    assert "2024-01-01" in day2_targets

    # Both reference Project Alpha
    assert "Project Alpha" in day1_targets
    assert "Project Alpha" in day2_targets
