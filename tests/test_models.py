from pathlib import Path

from vault_explorer.models import Link, LinkType, Note


def test_link_creation():
    link = Link(
        link_type=LinkType.WIKILINK,
        target="Note Name",
        display_text=None,
        section=None,
        line_number=10,
        raw_text="[[Note Name]]",
    )
    assert link.target == "Note Name"
    assert link.line_number == 10
    assert link.raw_text == "[[Note Name]]"


def test_link_immutability():
    link = Link(
        link_type=LinkType.WIKILINK,
        target="Note",
        display_text=None,
        section=None,
        line_number=1,
        raw_text="[[Note]]",
    )
    try:
        link.target = "Different"
        assert False, "Should not be able to modify frozen dataclass"
    except AttributeError:
        pass  # Expected


def test_note_creation():
    note = Note(
        path=Path("/vault/Note.md"),
        title="Note",
        content="Some content",
        frontmatter={"tags": ["test"]},
        links=(),
    )
    assert note.title == "Note"
    assert note.content == "Some content"
    assert note.frontmatter["tags"] == ["test"]


def test_note_with_links():
    link = Link(
        link_type=LinkType.WIKILINK,
        target="Other",
        display_text=None,
        section=None,
        line_number=5,
        raw_text="[[Other]]",
    )
    note = Note(
        path=Path("/vault/Note.md"),
        title="Note",
        content="Content with [[Other]]",
        frontmatter={},
        links=(link,),
    )
    assert len(note.links) == 1
    assert note.links[0].target == "Other"
