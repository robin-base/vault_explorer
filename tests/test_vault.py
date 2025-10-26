from pathlib import Path

from vault_explorer.models import Link, LinkType
from vault_explorer.vault import VaultService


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
    assert note.frontmatter["title"] == "Index"
    assert note.frontmatter["tags"] == ["index", "hub"]
    assert len(note.links) > 0

    # Check link line numbers account for frontmatter
    for link in note.links:
        assert link.line_number > 4  # After frontmatter


def test_get_all_notes():
    vault_path = Path(__file__).parent / "test_vault"
    vault = VaultService(vault_path)

    notes = vault.get_all_notes()

    assert len(notes) == 6  # All 6 markdown files
    titles = [n.title for n in notes]
    assert "Index" in titles
    assert "Orphan" in titles
    assert "Project Alpha" in titles
    assert "2024-01-01" in titles


def test_notes_cached():
    vault_path = Path(__file__).parent / "test_vault"
    vault = VaultService(vault_path)

    # Load note twice
    vault.load_note(vault_path / "Orphan.md")
    vault.load_note(vault_path / "Orphan.md")

    # Should be cached
    assert "Orphan" in vault._notes_cache


def test_get_note_by_title():
    vault_path = Path(__file__).parent / "test_vault"
    vault = VaultService(vault_path)

    vault.get_all_notes()  # Populate cache

    note = vault.get_note_by_title("Project Alpha")
    assert note is not None
    assert note.title == "Project Alpha"

    # Case insensitive
    note2 = vault.get_note_by_title("project alpha")
    assert note2 is not None
    assert note2.title == "Project Alpha"

    # Not found
    note3 = vault.get_note_by_title("Nonexistent")
    assert note3 is None


def test_resolve_wikilink():
    vault_path = Path(__file__).parent / "test_vault"
    vault = VaultService(vault_path)

    source = vault.load_note(vault_path / "Index.md")

    # Find a wikilink in the source
    wikilink = next(link for link in source.links if link.target == "Project Alpha")

    resolved = vault.resolve_link(wikilink, source)

    assert resolved is not None
    assert resolved.name == "Project Alpha.md"
    assert resolved.exists()


def test_resolve_markdown_link():
    vault_path = Path(__file__).parent / "test_vault"
    vault = VaultService(vault_path)

    source = vault.load_note(vault_path / "Index.md")

    # Find markdown link
    md_link = next(link for link in source.links if link.link_type == LinkType.MARKDOWN)

    resolved = vault.resolve_link(md_link, source)

    assert resolved is not None
    assert resolved.exists()


def test_resolve_broken_link():
    vault_path = Path(__file__).parent / "test_vault"
    vault = VaultService(vault_path)

    source = vault.load_note(vault_path / "Index.md")

    # Create fake broken link
    broken_link = Link(
        link_type=LinkType.WIKILINK,
        target="Nonexistent Note",
        display_text=None,
        section=None,
        line_number=1,
        raw_text="[[Nonexistent Note]]",
    )

    resolved = vault.resolve_link(broken_link, source)
    assert resolved is None


def test_calculate_backlinks():
    vault_path = Path(__file__).parent / "test_vault"
    vault = VaultService(vault_path)

    vault.get_all_notes()  # Load all notes
    backlinks = vault.calculate_backlinks()

    # Project Alpha should have backlinks from Index and Beta
    alpha_backlinks = backlinks.get("Project Alpha", [])
    assert len(alpha_backlinks) >= 2

    # Orphan should have no backlinks
    orphan_backlinks = backlinks.get("Orphan", [])
    assert len(orphan_backlinks) == 0


def test_get_connected_notes_single_level():
    """Test traversing links one level deep."""
    vault_path = Path(__file__).parent / "fixtures" / "sample_vault"
    vault = VaultService(vault_path)

    # Load anchor note that links to others
    anchor = vault.load_note(vault_path / "projects" / "Project Phoenix.md")

    # Get connected notes at depth 1
    connected = vault.get_connected_notes(anchor, depth=1)

    # Should include notes that Phoenix links to
    titles = {note.title for note in connected}
    assert "Sarah" in titles
    assert "Q4 Roadmap" in titles
    assert len(connected) >= 2


def test_get_connected_notes_with_backlinks():
    """Test including backlinks (notes that link TO anchor)."""
    vault_path = Path(__file__).parent / "fixtures" / "sample_vault"
    vault = VaultService(vault_path)

    # Load all notes first to populate cache (needed for backlinks)
    vault.get_all_notes()

    # Load note that is referenced by others
    anchor = vault.load_note(vault_path / "people" / "Sarah.md")

    # Get connected notes including backlinks
    connected = vault.get_connected_notes(anchor, depth=1, include_backlinks=True)

    # Should include notes that link to Sarah
    titles = {note.title for note in connected}
    assert "Project Phoenix" in titles


def test_get_connected_notes_avoids_cycles():
    """Test that circular references don't cause infinite loops."""
    vault_path = Path(__file__).parent / "fixtures" / "sample_vault"
    vault = VaultService(vault_path)

    # Create notes with circular refs: A → B → C → A
    # Should traverse without hanging
    anchor = vault.load_note(vault_path / "circular" / "A.md")
    connected = vault.get_connected_notes(anchor, depth=3)

    # Should stop and return finite set
    assert len(connected) > 0
    assert len(connected) < 100  # Sanity check
