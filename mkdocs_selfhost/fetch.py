"""
Downloads files over HTTP, keeping a cache so a rebuild does not download
them again.
"""
from pathlib import Path

import hashlib
import urllib.request

DEFAULT_USER_AGENT = "Mozilla/5.0 (compatible; mkdocs-selfhost)"
"""
What the downloader calls itself. It is a plain, generic name; it carries no
details of the person or the project.
"""


class FetchError(Exception):
    """
    A file could not be downloaded.
    """


class Fetcher:
    """
    Downloads files, with an on-disk cache.
    """

    def __init__(
        self,
        cache_dir:Path|None,
        user_agent:str=DEFAULT_USER_AGENT,
        timeout:float=30.0,
    ) -> None:
        """
        Set up the downloader.

        Args:
            cache_dir: where downloads are kept between builds, or None for
                       no cache
            user_agent: what to call this client in requests
            timeout: seconds to wait on one request
        """
        self.cache_dir:Path|None = cache_dir
        self.user_agent:str = user_agent
        self.timeout:float = timeout

    def fetch(self, url:str) -> tuple[bytes, str]:
        """
        Get a file, from the cache if it is there.

        Args:
            url: an http or https address

        Returns:
            the file's bytes and its content type (without parameters)

        Raises:
            FetchError: when the file cannot be downloaded
        """
        ret:tuple[bytes, str]|None = self._read_cache(url)

        if (ret is None):
            ret = self._download(url)
            self._write_cache(url, ret)

        return ret

    def _key(self, url:str) -> str:
        """
        Name a cache entry for an address.

        Args:
            url: the address

        Returns:
            a file-name-safe hash of the address
        """
        return hashlib.sha256(url.encode("utf-8")).hexdigest()

    def _read_cache(self, url:str) -> tuple[bytes, str]|None:
        """
        Look for an address in the cache.

        Args:
            url: the address

        Returns:
            the cached bytes and content type, or None when not cached
        """
        ret:tuple[bytes, str]|None = None

        if (self.cache_dir is not None):
            data_path = self.cache_dir / (self._key(url) + ".data")
            type_path = self.cache_dir / (self._key(url) + ".type")

            if ((data_path.is_file()) and (type_path.is_file())):
                ret = (
                    data_path.read_bytes(),
                    type_path.read_text(encoding="utf-8"),
                )

        return ret

    def _write_cache(self, url:str, entry:tuple[bytes, str]) -> None:
        """
        Keep a download in the cache.

        Args:
            url: the address
            entry: the bytes and content type to keep
        """
        if (self.cache_dir is not None):
            self.cache_dir.mkdir(parents=True, exist_ok=True)
            data_path = self.cache_dir / (self._key(url) + ".data")
            type_path = self.cache_dir / (self._key(url) + ".type")

            data_path.write_bytes(entry[0])
            type_path.write_text(entry[1], encoding="utf-8")

    def _download(self, url:str) -> tuple[bytes, str]:
        """
        Download an address.

        Args:
            url: an http or https address

        Returns:
            the bytes and the content type

        Raises:
            FetchError: when the download fails
        """
        ret:tuple[bytes, str] = (b"", "")
        request = urllib.request.Request(
            url,
            headers={"User-Agent": self.user_agent},
        )

        if (not url.lower().startswith(("http://", "https://"))):
            raise FetchError(f"Not an http address: {url}")

        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as reply:
                content_type = reply.headers.get("Content-Type", "")
                ret = (reply.read(), content_type.split(";")[0].strip().lower())
        except OSError as error:
            raise FetchError(f"Cannot download {url}: {error}") from error

        return ret
