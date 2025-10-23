import re
from zwei.models import Link, LinkType


class LinkParser:
    """Parses links from Obsidian markdown content."""

    # Regex patterns for different link types
    WIKILINK_PATTERN = r'\[\[([^\]]+)\]\]'

    def parse_links(self, content: str, frontmatter_lines: int = 0) -> list[Link]:
        """Extract all links from markdown content.

        Args:
            content: Markdown text to parse
            frontmatter_lines: Number of lines occupied by frontmatter (for line offset)

        Returns:
            List of Link objects found in content
        """
        links = []
        links.extend(self._parse_wikilinks(content, frontmatter_lines))
        return links

    def _parse_wikilinks(self, content: str, offset: int = 0) -> list[Link]:
        """Find [[Note]] and [[Note|Display Text]]."""
        links = []
        for match in re.finditer(self.WIKILINK_PATTERN, content):
            raw_text = match.group(0)
            inner = match.group(1)

            # Calculate line number
            line_num = content[:match.start()].count('\n') + 1 + offset

            # Check for display text: [[Note|Display]]
            if '|' in inner:
                target, display = inner.split('|', 1)
                target = target.strip()
                display = display.strip()
            else:
                target = inner.strip()
                display = None

            # Check for section: [[Note#Section]]
            section = None
            if '#' in target:
                target, section = target.split('#', 1)
                target = target.strip()
                section = section.strip()

            link = Link(
                link_type=LinkType.WIKILINK,
                target=target,
                display_text=display,
                section=section,
                line_number=line_num,
                raw_text=raw_text
            )
            links.append(link)

        return links
