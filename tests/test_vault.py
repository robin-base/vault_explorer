from pathlib import Path
from zwei.vault import VaultService
from zwei.models import Link, LinkType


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
    note1 = vault.load_note(vault_path / "Orphan.md")
    note2 = vault.load_note(vault_path / "Orphan.md")

    # Should be cached (but different objects due to immutability)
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
    wikilink = next(l for l in source.links if l.target == "Project Alpha")

    resolved = vault.resolve_link(wikilink, source)

    assert resolved is not None
    assert resolved.name == "Project Alpha.md"
    assert resolved.exists()


def test_resolve_markdown_link():
    vault_path = Path(__file__).parent / "test_vault"
    vault = VaultService(vault_path)

    source = vault.load_note(vault_path / "Index.md")

    # Find markdown link
    md_link = next(l for l in source.links if l.link_type == LinkType.MARKDOWN)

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
        raw_text="[[Nonexistent Note]]"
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
