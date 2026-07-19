"""Loading and normalization of local or remote path lists."""

from __future__ import annotations

from collections.abc import Iterable
from pathlib import Path
from urllib.parse import urlsplit

import requests
from requests import Response


class PathListError(Exception):
    """Base exception for path-list loading errors."""


class PathListNotFoundError(PathListError):
    """Raised when a local path-list file does not exist."""


class PathListReadError(PathListError):
    """Raised when a path list cannot be read."""


class RemotePathListError(PathListError):
    """Raised when a remote path list cannot be downloaded."""


class RemotePathListTooLargeError(RemotePathListError):
    """Raised when a remote path list exceeds the configured size limit."""


def is_remote_source(source: str) -> bool:

    parsed_source = urlsplit(source)

    return parsed_source.scheme.lower() in {"http", "https"}


def normalize_path(raw_path: str) -> str:

    return raw_path.strip().lstrip("/")


def parse_paths(lines: Iterable[str]) -> list[str]:

    unique_paths: dict[str, None] = {}

    for raw_line in lines:
        stripped_line = raw_line.strip()

        if not stripped_line:
            continue

        if stripped_line.startswith("#"):
            continue

        normalized_path = normalize_path(stripped_line)
        unique_paths.setdefault(normalized_path, None)

    return list(unique_paths)


def load_paths(
    source: str,
    *,
    user_agent: str,
    remote_timeout_seconds: float,
    verify_tls: bool,
    max_remote_size_bytes: int,
) -> list[str]:

    if is_remote_source(source):
        text_content = _download_remote_text(
            source,
            user_agent=user_agent,
            timeout_seconds=remote_timeout_seconds,
            verify_tls=verify_tls,
            max_size_bytes=max_remote_size_bytes,
        )
    else:
        text_content = _read_local_text(Path(source))

    return parse_paths(text_content.splitlines())


def _read_local_text(file_path: Path) -> str:
    """Read a local UTF-8 path-list file."""

    if not file_path.exists():
        raise PathListNotFoundError(
            f"Path-list file does not exist: {file_path.resolve()}"
        )

    if not file_path.is_file():
        raise PathListReadError(
            f"Path-list source is not a regular file: "
            f"{file_path.resolve()}"
        )

    try:
        return file_path.read_text(encoding="utf-8")
    except UnicodeDecodeError as error:
        raise PathListReadError(
            f"Path-list file is not valid UTF-8: "
            f"{file_path.resolve()}"
        ) from error
    except OSError as error:
        raise PathListReadError(
            f"Could not read path-list file "
            f"{file_path.resolve()}: {error}"
        ) from error


def _download_remote_text(
    url: str,
    *,
    user_agent: str,
    timeout_seconds: float,
    verify_tls: bool,
    max_size_bytes: int,
) -> str:

    headers = {
        "User-Agent": user_agent,
        "Accept": "text/plain, text/*;q=0.9, */*;q=0.1",
    }

    try:
        with requests.get(
            url,
            headers=headers,
            timeout=timeout_seconds,
            allow_redirects=True,
            verify=verify_tls,
            stream=True,
        ) as response:
            response.raise_for_status()

            _validate_content_length(
                response,
                max_size_bytes=max_size_bytes,
            )

            raw_content = _read_limited_response_body(
                response,
                max_size_bytes=max_size_bytes,
            )

    except requests.Timeout as error:
        raise RemotePathListError(
            "Downloading the remote path list timed out after "
            f"{timeout_seconds:g} seconds: {url}"
        ) from error
    except requests.TooManyRedirects as error:
        raise RemotePathListError(
            f"The remote path list caused too many redirects: {url}"
        ) from error
    except requests.HTTPError as error:
        status_code = (
            error.response.status_code
            if error.response is not None
            else "unknown"
        )

        raise RemotePathListError(
            f"Remote path-list server returned HTTP {status_code}: {url}"
        ) from error
    except requests.SSLError as error:
        raise RemotePathListError(
            f"TLS validation failed while downloading the path list: "
            f"{error}"
        ) from error
    except requests.ConnectionError as error:
        raise RemotePathListError(
            f"Could not connect to the remote path-list server: {error}"
        ) from error
    except requests.RequestException as error:
        raise RemotePathListError(
            f"Could not download the remote path list: {error}"
        ) from error

    try:
        return raw_content.decode("utf-8-sig")
    except UnicodeDecodeError as error:
        raise RemotePathListError(
            f"Remote path list is not valid UTF-8: {url}"
        ) from error


def _validate_content_length(
    response: Response,
    *,
    max_size_bytes: int,
) -> None:

    content_length = response.headers.get("Content-Length")

    if content_length is None:
        return

    try:
        advertised_size = int(content_length)
    except ValueError:
        return

    if advertised_size > max_size_bytes:
        raise RemotePathListTooLargeError(
            "Remote path list exceeds the maximum allowed size of "
            f"{max_size_bytes} bytes."
        )


def _read_limited_response_body(
    response: Response,
    *,
    max_size_bytes: int,
) -> bytes:

    chunks: list[bytes] = []
    downloaded_size = 0

    for chunk in response.iter_content(chunk_size=16_384):
        if not chunk:
            continue

        downloaded_size += len(chunk)

        if downloaded_size > max_size_bytes:
            raise RemotePathListTooLargeError(
                "Remote path list exceeds the maximum allowed size of "
                f"{max_size_bytes} bytes."
            )

        chunks.append(chunk)

    return b"".join(chunks)