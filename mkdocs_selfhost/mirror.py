"""
Mirrors external files into a folder of the built site, and rewrites the
text that points at them.
"""
from collections.abc import Callable
from urllib.parse import urljoin
from urllib.parse import urlsplit

from mkdocs_selfhost_check import finder

import hashlib
import mimetypes
import posixpath
import re

FetchFunction = Callable[[str], tuple[bytes, str]]
"""
Gets a file for an address: its bytes and its content type.
"""

CSS_TYPES = {"text/css"}
"""
Content types that are stylesheets, whose own references are mirrored too.
"""

EXTRA_EXTENSIONS = {
    "application/javascript": ".js",
    "font/otf":               ".otf",
    "font/ttf":               ".ttf",
    "font/woff":              ".woff",
    "font/woff2":             ".woff2",
    "image/svg+xml":          ".svg",
    "image/webp":             ".webp",
    "text/css":               ".css",
    "text/javascript":        ".js",
}
"""
File extensions for content types the standard library does not know, or
names differently.
"""

PRECONNECT = re.compile(
    r"""rel\s*=\s*['"]?\s*(preconnect|dns-prefetch)""",
    re.IGNORECASE,
)
"""
Matches a link that only opens a connection to a host.
"""


MAGIC = [
    (b"\x89PNG\r\n\x1a\n",  "image/png"),
    (b"\xff\xd8\xff",         "image/jpeg"),
    (b"GIF8",                  "image/gif"),
    (b"wOF2",                  "font/woff2"),
    (b"wOFF",                  "font/woff"),
    (b"\x00\x01\x00\x00",     "font/ttf"),
    (b"OTTO",                  "font/otf"),
]
"""
The first bytes of file types that matter here, for when a server does not
say what a file is.
"""

GENERIC_TYPES = {"", "application/octet-stream"}
"""
Content types that say nothing about the file.
"""


def sniff_type(data:bytes) -> str|None:
    """
    Guess a file's content type from its first bytes.

    Args:
        data: the file's bytes

    Returns:
        a content type, or None when the bytes are not a known kind
    """
    ret:str|None = None

    for start, content_type in MAGIC:
        if (data.startswith(start)):
            ret = content_type

    return ret


def is_connect_only(source:str) -> bool:
    """
    Tell whether a tag only opens a connection to a host.

    Args:
        source: a start tag

    Returns:
        True for a `preconnect` or `dns-prefetch` link, which names a host
        and has no file to download
    """
    return (PRECONNECT.search(source) is not None)


def local_name(url:str, content_type:str) -> str:
    """
    Name the file an address is saved as.

    The name starts with a hash of the address, so two addresses never save
    to the same file, then keeps the original file name so it can be read.

    Args:
        url: the address that was downloaded
        content_type: what the server said the file is

    Returns:
        a file name, with an extension that matches the content
    """
    digest:str = hashlib.sha256(url.encode("utf-8")).hexdigest()[:10]
    base:str = posixpath.basename(urlsplit(url).path)
    stem:str = re.sub(r"[^A-Za-z0-9._-]", "-", posixpath.splitext(base)[0])
    extension:str = posixpath.splitext(base)[1].lower()

    # Prefer what the server says the file is over what the address says.
    wanted = EXTRA_EXTENSIONS.get(content_type)

    if (wanted is None):
        wanted = mimetypes.guess_extension(content_type)

    if (wanted is not None):
        extension = wanted

    if (stem == ""):
        stem = "file"

    return f"{digest}-{stem}{extension}"


def rewrite_css(css:str, local:dict[str, str]) -> str:
    """
    Point the addresses in a stylesheet at local files.

    Args:
        css: stylesheet text
        local: each address to replace, and what to put in its place

    Returns:
        the stylesheet with those addresses replaced
    """
    def swap(match:re.Match) -> str:
        """
        Replace the address at the end of one match.
        """
        address:str = match.group(1)
        ret:str = match.group(0)

        if (address in local):
            ret = ret[:len(ret) - len(address)] + local[address]

        return ret

    ret:str = finder.CSS_URL.sub(swap, css)
    ret = finder.CSS_IMPORT.sub(swap, ret)

    return ret


def rewrite_page(
    html:str,
    tagged:list[tuple[str, str]],
    local:dict[str, str],
    dropped:set[str],
) -> str:
    """
    Point a page's tags at local files, and drop tags that only connect out.

    Only the tag an address was found in is changed, so a plain link to the
    same address elsewhere in the page is left alone.

    Args:
        html: the built page
        tagged: what `finder.find_tagged_in_page` found
        local: each address to replace, and what to put in its place
        dropped: addresses whose `preconnect` or `dns-prefetch` link is
                 removed

    Returns:
        the page with its tags rewritten
    """
    ret:str = html
    by_source:dict[str, list[str]] = {}

    for source, address in tagged:
        by_source.setdefault(source, []).append(address)

    for source, addresses in by_source.items():
        replacement:str = source

        if ((PRECONNECT.search(source)) and (addresses[0] in dropped)):
            replacement = ""
        else:
            for address in addresses:
                if (address in local):
                    replacement = replacement.replace(address, local[address])

        if (replacement != source):
            ret = ret.replace(source, replacement)

    return ret


class Mirror:
    """
    Downloads external files once and remembers where each was saved.

    Stylesheets are rewritten as they are saved, and what they load is
    mirrored in turn, so a font stylesheet brings its font files with it.
    """

    def __init__(
        self,
        fetch:FetchFunction,
        leave_alone:set[str],
    ) -> None:
        """
        Start with nothing downloaded.

        Args:
            fetch: how to get a file for an address
            leave_alone: lower-case hosts that are never mirrored (the site
                         itself, and any the project chose to skip)
        """
        self.fetch:FetchFunction = fetch
        self.leave_alone:set[str] = leave_alone
        self.files:dict[str, bytes] = {}
        self.names:dict[str, str] = {}
        self.failures:list[str] = []
        self._failed:set[str] = set()

    def mirror(self, url:str) -> str|None:
        """
        Download one address, if it is not already, and name its file.

        Args:
            url: an absolute address, or a protocol-relative one

        Returns:
            the saved file's name, or None when it could not be downloaded
        """
        ret:str|None = None
        address:str = url

        if (address.startswith("//")):
            address = "https:" + address

        if (address in self.names):
            ret = self.names[address]
        elif (address in self._failed):
            ret = None
        else:
            ret = self._save(address)

        return ret

    def _save(self, address:str) -> str|None:
        """
        Download an address and store it.

        Args:
            address: an absolute http or https address

        Returns:
            the saved file's name, or None when the download failed
        """
        ret:str|None = None

        try:
            data, content_type = self.fetch(address)
        except Exception as error:
            self.failures.append(f"{address}: {error}")
            self._failed.add(address)
            data = b""
            content_type = ""
        else:
            if (content_type in GENERIC_TYPES):
                content_type = sniff_type(data) or content_type

            ret = local_name(address, content_type)
            # Record the name first, so a stylesheet that loads itself
            # does not loop.
            self.names[address] = ret

            if (content_type in CSS_TYPES):
                data = self._mirror_css(address, data)

            self.files[ret] = data

        return ret

    def _mirror_css(self, address:str, data:bytes) -> bytes:
        """
        Mirror what a downloaded stylesheet loads, and point it there.

        Args:
            address: where the stylesheet came from
            data: the stylesheet's bytes

        Returns:
            the rewritten stylesheet's bytes
        """
        css:str = data.decode("utf-8", errors="replace")
        local:dict[str, str] = {}

        for reference in finder.find_in_css(css):
            target:str = urljoin(address, reference)

            if (finder.is_external(target, self.leave_alone)):
                name = self.mirror(target)

                if (name is not None):
                    local[reference] = name

        return rewrite_css(css, local).encode("utf-8")
