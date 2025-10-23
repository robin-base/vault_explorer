from pathlib import Path
from zwei.vault import VaultService


def test_load_note():
    vault_path = Path(__file__).parent / "test_vault"
    vault = VaultService(vault_path)

    note_path = vault_path / "Orphan.md"
    note = vault.load_note(note_path)

    assert note.title == "Orphan"
    assert note.path == note_path
    assert "no links" in note.content
    assert len(note.links) == 0


def test_load_note_with_frontmatter_and_links():
    vault_path = Path(__file__).parent / "test_vault"
    vault = VaultService(vault_path)

    note_path = vault_path / "Index.md"
    note = vault.load_note(note_path)

    assert note.title == "Index"
    assert note.frontmatter['title'] == 'Index'
    assert note.frontmatter['tags'] == ['index', 'hub']
    assert len(note.links) > 0

    # Check link line numbers account for frontmatter
    for link in note.links:
        assert link.line_number > 4  # After frontmatter
