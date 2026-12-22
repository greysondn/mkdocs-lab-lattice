"""
A Markdown extension for links to API symbols by dotted name:
`[text][pkg.mod.Name]`.

It leaves the choice of page and anchor to the build (the `api` plugin), so a
link keeps working when the pages are arranged differently. A reference-style
link whose name is defined in the page (`[name]: address`) is left to
Markdown's own handling, which runs first.
"""
import xml.etree.ElementTree as etree

from markdown.extensions import Extension
from markdown.inlinepatterns import InlineProcessor

PATTERN = r"\[([^\[\]]+)\]\[((?:[a-z]+/)?[A-Za-z_][\w.]*)\]"
"""
A link with a dotted name where an address would be.
"""


class XrefProcessor(InlineProcessor):
    """
    Turns `[text][pkg.mod.Name]` into a placeholder link, which the plugin
    fills in once it knows where every symbol is.
    """

    def handleMatch(self, match, data):
        """
        Make the placeholder.

        Args:
            match: the regular expression match
            data: the text being processed

        Returns:
            The element and the span of text it replaces.
        """
        # A span, not a link: MkDocs checks every link for an address.
        element = etree.Element("span")
        element.set("class", "xref")
        element.set("data-xref", match.group(2))
        element.text = match.group(1)

        return element, match.start(0), match.end(0)


class XrefExtension(Extension):
    """
    Registers the processor, just below Markdown's own reference links.
    """

    def extendMarkdown(self, md) -> None:
        """
        Add the processor.

        Args:
            md: the Markdown instance
        """
        md.inlinePatterns.register(XrefProcessor(PATTERN, md), "xref", 165)


def makeExtension(**kwargs) -> XrefExtension:
    """
    The entry point Markdown looks for.

    Args:
        kwargs: options, of which there are none

    Returns:
        The extension.
    """
    return XrefExtension(**kwargs)
