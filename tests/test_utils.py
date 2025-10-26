from pathlib import Path

from vault_explorer import VaultService, extract_all_tags


def test_extract_tags_from_frontmatter():
    """Test extracting tags from frontmatter."""
    vault = VaultService(Path("tests/fixtures/sample_vault"))
    note = vault.load_note(Path("tests/fixtures/sample_vault/projects/Project Phoenix.md"))

    tags = extract_all_tags(note)

    assert "project" in tags


def test_extract_tags_from_content(tmp_path):
    """Test extracting #tags from content."""
    # Create temporary vault
    vault_path = tmp_path / "test_vault"
    vault_path.mkdir()
    (vault_path / ".obsidian").mkdir()

    test_note_path = vault_path / "test_tags.md"
    test_note_path.write_text("# Test\n\nThis has #meeting and #action-item tags.")

    vault = VaultService(vault_path)
    note = vault.load_note(test_note_path)
    tags = extract_all_tags(note)

    assert "meeting" in tags
    assert "action-item" in tags
    # No cleanup needed - tmp_path is automatically removed


def test_extract_tags_from_both(tmp_path):
    """Test extracting tags from both frontmatter and content."""
    # Create temporary vault
    vault_path = tmp_path / "test_vault"
    vault_path.mkdir()
    (vault_path / ".obsidian").mkdir()

    # Create note with both
    test_note_path = vault_path / "test_both.md"
    test_note_path.write_text("""---
tags: [frontmatter-tag]
---

# Test

Content has #content-tag here.
""")

    vault = VaultService(vault_path)
    note = vault.load_note(test_note_path)
    tags = extract_all_tags(note)

    assert "frontmatter-tag" in tags
    assert "content-tag" in tags
    assert len(tags) == 2
    # No cleanup needed - tmp_path is automatically removed
