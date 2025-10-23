from zwei.parser import LinkParser
from zwei.models import LinkType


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
