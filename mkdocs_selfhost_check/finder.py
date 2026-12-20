"""
Finds the external resources a page or a stylesheet asks the browser to load.

A resource is external when it is loaded from a host other than the site's
own, which tells that host who visited. Plain links (`<a href>`) are not
resources, and nothing is checked in `<meta>` tags, because a visitor's
browser does not load them.
"""
from html.parser import HTMLParser
from urllib.parse import urlsplit

import re

LOADING_TAGS = {
    "audio":  ["src"],
    "embed":  ["src"],
    "iframe": ["src"],
    "img":    ["src", "srcset"],
    "input":  ["src"],
    "object": ["data"],
    "script": ["src"],
    "source": ["src", "srcset"],
    "track":  ["src"],
    "video":  ["src", "poster"],
}
"""
HTML tags that load something, and the attributes that name it.
"""

LOADING_RELS = {
    "apple-touch-icon",
    "dns-prefetch",
    "icon",
    "manifest",
    "mask-icon",
    "modulepreload",
    "preconnect",
    "prefetch",
    "preload",
    "stylesheet",
}
"""
Values of a `<link rel>` that make the browser contact the address.
"""

CSS_URL = re.compile(r"""url\(\s*['"]?([^'")]+)""", re.IGNORECASE)
"""
Matches the address inside `url(...)` in CSS.
"""

CSS_IMPORT = re.compile(r"""@import\s+['"]([^'"]+)""", re.IGNORECASE)
"""
Matches the address in `@import "..."` in CSS.
"""


def host_of(address:str) -> str|None:
    """
    Get the host an address would be loaded from.

    Args:
        address: a URL as written in a page or stylesheet

    Returns:
        the lower-case host name, or None when the address is relative or
        has no host (a path, a `data:` URL, a fragment)
    """
    ret:str|None = None
    text:str = address.strip()

    # A protocol-relative address has a host but no scheme.
    if (text.startswith("//")):
        text = "https:" + text

    parts = urlsplit(text)

    if ((parts.scheme in ("http", "https")) and (parts.hostname)):
        ret = parts.hostname.lower()

    return ret


def split_srcset(value:str) -> list[str]:
    """
    Pull the addresses out of a `srcset` attribute.

    Args:
        value: the attribute text, such as "a.png 1x, b.png 2x"

    Returns:
        the addresses, without their size descriptors
    """
    ret:list[str] = []

    for candidate in value.split(","):
        words = candidate.split()

        if (len(words) > 0):
            ret.append(words[0])

    return ret


class _PageParser(HTMLParser):
    """
    Collects the addresses a page's tags load.
    """

    def __init__(self) -> None:
        """
        Start with nothing found.
        """
        super().__init__()
        self.addresses:list[str] = []
        self.tagged:list[tuple[str, str]] = []
        self._in_style:bool = False

    def _note(self, source:str, address:str) -> None:
        """
        Record one address and the text it was found in.

        Args:
            source: the start tag, or the body of a `<style>` element
            address: the address found in it
        """
        self.addresses.append(address)
        self.tagged.append((source, address))

    def handle_starttag(self, tag:str, attrs:list[tuple[str, str|None]]) -> None:
        """
        Note the addresses one tag loads.

        Args:
            tag: the tag name
            attrs: its attributes, as name and value pairs
        """
        values:dict[str, str] = {}
        source:str = self.get_starttag_text() or ""

        for name, value in attrs:
            if (value is not None):
                values[name] = value

        # Tags that load whatever their attributes name.
        for name in LOADING_TAGS.get(tag, []):
            if (name in values):
                if (name == "srcset"):
                    for address in split_srcset(values[name]):
                        self._note(source, address)
                else:
                    self._note(source, values[name])

        # A link loads only when its relation says so.
        if ((tag == "link") and ("href" in values)):
            rels = set(values.get("rel", "").lower().split())

            if (len(rels & LOADING_RELS) > 0):
                self._note(source, values["href"])

        # Inline styles can load things too.
        if ("style" in values):
            for address in find_in_css(values["style"]):
                self._note(source, address)

        self._in_style = (tag == "style")

    def handle_endtag(self, tag:str) -> None:
        """
        Leave a `<style>` element when it ends.

        Args:
            tag: the tag name
        """
        if (tag == "style"):
            self._in_style = False

    def handle_data(self, data:str) -> None:
        """
        Read the body of a `<style>` element.

        Args:
            data: text inside the current element
        """
        if (self._in_style):
            for address in find_in_css(data):
                self._note(data, address)


def find_in_css(css:str) -> list[str]:
    """
    Find the addresses a piece of CSS loads.

    Args:
        css: stylesheet text, or the value of a `style` attribute

    Returns:
        every address in a `url(...)` or an `@import`
    """
    ret:list[str] = []

    ret.extend(CSS_URL.findall(css))
    ret.extend(CSS_IMPORT.findall(css))

    return ret


def find_in_page(html:str) -> list[str]:
    """
    Find the addresses a page's HTML loads.

    Args:
        html: the built page

    Returns:
        every address that a tag in the page makes the browser load
    """
    parser = _PageParser()

    parser.feed(html)
    parser.close()

    return parser.addresses


def find_tagged_in_page(html:str) -> list[tuple[str, str]]:
    """
    Find the addresses a page's HTML loads, with where each was found.

    Args:
        html: the built page

    Returns:
        pairs of the text an address sits in (a start tag, or the body of a
        `<style>` element) and the address
    """
    parser = _PageParser()

    parser.feed(html)
    parser.close()

    return parser.tagged


def is_external(address:str, own_hosts:set[str]) -> bool:
    """
    Tell whether an address is loaded from another host.

    Args:
        address: an address found in a page or stylesheet
        own_hosts: lower-case hosts that count as the site itself

    Returns:
        True when the address has a host that is not one of `own_hosts`
    """
    host = host_of(address)

    return ((host is not None) and (host not in own_hosts))


def find_external(
    addresses:list[str],
    own_hosts:set[str],
) -> list[str]:
    """
    Keep the addresses that are loaded from another host.

    Args:
        addresses: addresses found in a page or stylesheet
        own_hosts: lower-case hosts that count as the site itself

    Returns:
        the addresses whose host is not one of `own_hosts`
    """
    ret:list[str] = []

    for address in addresses:
        host = host_of(address)

        if ((host is not None) and (host not in own_hosts)):
            ret.append(address)

    return ret
