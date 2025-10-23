import frontmatter

from vault_explorer.models import LinkType
from vault_explorer.parser import LinkParser


def test_parse_simple_wikilink():
    parser = LinkParser()
    content = "Some text [[Note Name]] more text"
    links = parser.parse_links(content)

    assert len(links) == 1
    assert links[0].link_type == LinkType.WIKILINK
    assert links[0].target == "Note Name"
    assert links[0].display_text is None
    assert links[0].raw_text == "[[Note Name]]"


def test_parse_wikilink_with_display():
    parser = LinkParser()
    content = "Check [[Note Name|custom display]] here"
    links = parser.parse_links(content)

    assert len(links) == 1
    assert links[0].target == "Note Name"
    assert links[0].display_text == "custom display"
    assert links[0].raw_text == "[[Note Name|custom display]]"


def test_parse_wikilink_with_section():
    parser = LinkParser()
    content = "See [[Note#Heading]] for details"
    links = parser.parse_links(content)

    assert len(links) == 1
    assert links[0].target == "Note"
    assert links[0].section == "Heading"
    assert links[0].display_text is None


def test_parse_multiple_wikilinks():
    parser = LinkParser()
    content = """First [[Note A]] then [[Note B]].
And [[Note C]] on line 2."""
    links = parser.parse_links(content)

    assert len(links) == 3
    assert links[0].target == "Note A"
    assert links[0].line_number == 1
    assert links[1].target == "Note B"
    assert links[1].line_number == 1
    assert links[2].target == "Note C"
    assert links[2].line_number == 2


def test_parse_embed():
    parser = LinkParser()
    content = "Here is ![[Embedded Note]] content"
    links = parser.parse_links(content)

    assert len(links) == 1
    assert links[0].link_type == LinkType.EMBED
    assert links[0].target == "Embedded Note"
    assert links[0].raw_text == "![[Embedded Note]]"


def test_parse_embed_and_wikilink():
    parser = LinkParser()
    content = "Link [[Note A]] and embed ![[Note B]]"
    links = parser.parse_links(content)

    assert len(links) == 2
    # First should be embed (parsed first)
    assert links[0].link_type == LinkType.EMBED
    assert links[0].target == "Note B"
    # Second should be wikilink
    assert links[1].link_type == LinkType.WIKILINK
    assert links[1].target == "Note A"


def test_parse_markdown_link():
    parser = LinkParser()
    content = "Check [this note](note.md) out"
    links = parser.parse_links(content)

    assert len(links) == 1
    assert links[0].link_type == LinkType.MARKDOWN
    assert links[0].target == "note.md"
    assert links[0].display_text == "this note"
    assert links[0].raw_text == "[this note](note.md)"


def test_skip_external_links():
    parser = LinkParser()
    content = "Visit [Google](https://google.com) and [note](local.md)"
    links = parser.parse_links(content)

    assert len(links) == 1
    assert links[0].target == "local.md"


def test_ignore_links_in_code_blocks():
    parser = LinkParser()
    content = """Regular [[Link A]]

```python
# This [[Link B]] should be ignored
code with [[Link C]]
```

Another [[Link D]]"""
    links = parser.parse_links(content)

    assert len(links) == 2
    assert links[0].target == "Link A"
    assert links[1].target == "Link D"


def test_ignore_links_in_inline_code():
    parser = LinkParser()
    content = "See [[Note A]] and `[[Note B]]` and [[Note C]]"
    links = parser.parse_links(content)

    assert len(links) == 2
    assert links[0].target == "Note A"
    assert links[1].target == "Note C"


def test_parse_frontmatter():
    content = """---
title: My Note
tags: [python, obsidian]
date: 2024-01-15
---

Content here with [[Link]]"""

    # Use python-frontmatter library
    post = frontmatter.loads(content)

    assert post.metadata["title"] == "My Note"
    assert post.metadata["tags"] == ["python", "obsidian"]
    assert post.content == "Content here with [[Link]]"


def test_parse_links_with_frontmatter():
    parser = LinkParser()
    content = """---
title: My Note
---

First [[Link A]] on line 5
Second [[Link B]] on line 6"""

    # Parse frontmatter separately
    post = frontmatter.loads(content)
    # Count newlines including the blank line after frontmatter
    frontmatter_lines = content[: content.find("---", 3) + 5].count("\n")

    links = parser.parse_links(post.content, frontmatter_lines)

    assert len(links) == 2
    assert links[0].line_number == 5  # After frontmatter
    assert links[1].line_number == 6
