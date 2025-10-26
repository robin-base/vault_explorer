import re

from vault_explorer.models import Note


def extract_all_tags(note: Note) -> set[str]:
    """Extract all tags from note's frontmatter and content.

    Args:
        note: Note to extract tags from

    Returns:
        Set of tag strings (without # prefix)
    """
    tags = set()

    # Extract from frontmatter
    if "tags" in note.frontmatter:
        fm_tags = note.frontmatter["tags"]
        if isinstance(fm_tags, list):
            tags.update(tag.lstrip("#") for tag in fm_tags)
        elif isinstance(fm_tags, str):
            tags.add(fm_tags.lstrip("#"))

    # Extract from content (#tag format)
    # Match #word, #word-word, but not ##heading
    tag_pattern = r'(?<!\#)\#([a-zA-Z0-9-]+)'
    content_tags = re.findall(tag_pattern, note.content)
    tags.update(content_tags)

    return tags
