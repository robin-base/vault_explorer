from pathlib import Path

from vault_explorer import VaultService, extract_all_tags


def test_extract_tags_from_frontmatter():
    """Test extracting tags from frontmatter."""
    vault = VaultService(Path("tests/fixtures/sample_vault"))
    note = vault.load_note(Path("tests/fixtures/sample_vault/projects/Project Phoenix.md"))

    tags = extract_all_tags(note)

    assert "project" in tags


def test_extract_tags_from_content():
    """Test extracting #tags from content."""
    vault = VaultService(Path("tests/fixtures/sample_vault"))

    # Create note with content tags
    test_note_path = Path("tests/fixtures/sample_vault/test_tags.md")
    test_note_path.write_text("# Test\n\nThis has #meeting and #action-item tags.")

    note = vault.load_note(test_note_path)
    tags = extract_all_tags(note)

    assert "meeting" in tags
    assert "action-item" in tags

    # Cleanup
    test_note_path.unlink()


def test_extract_tags_from_both():
    """Test extracting tags from both frontmatter and content."""
    vault = VaultService(Path("tests/fixtures/sample_vault"))

    # Create note with both
    test_note_path = Path("tests/fixtures/sample_vault/test_both.md")
    test_note_path.write_text("""---
tags: [frontmatter-tag]
---

# Test

Content has #content-tag here.
""")

    note = vault.load_note(test_note_path)
    tags = extract_all_tags(note)

    assert "frontmatter-tag" in tags
    assert "content-tag" in tags
    assert len(tags) == 2

    # Cleanup
    test_note_path.unlink()
