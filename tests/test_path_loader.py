

from __future__ import annotations

from pathlib import Path

import pytest
import responses

from website_path_checker.path_loader import (
    PathListNotFoundError,
    RemotePathListError,
    RemotePathListTooLargeError,
    is_remote_source,
    load_paths,
    normalize_path,
    parse_paths,
)


DEFAULT_LOAD_OPTIONS: dict[str, object] = {
    "user_agent": "WebsitePathChecker/Test",
    "remote_timeout_seconds": 5.0,
    "verify_tls": True,
    "max_remote_size_bytes": 1_024_000,
}


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("https://example.com/list.txt", True),
        ("http://example.com/list.txt", True),
        ("HTTPS://example.com/list.txt", True),
        ("subdomains.txt", False),
        (r"Y:\folder\subdomains.txt", False),
        ("/home/user/subdomains.txt", False),
        ("ftp://example.com/list.txt", False),
    ],
)
def test_is_remote_source(
    source: str,
    expected: bool,
) -> None:
    assert is_remote_source(source) is expected


@pytest.mark.parametrize(
    ("raw_path", "expected"),
    [
        ("admin", "admin"),
        ("/admin", "admin"),
        ("///admin/users", "admin/users"),
        ("  /login  ", "login"),
        ("/", ""),
        ("////", ""),
    ],
)
def test_normalize_path(
    raw_path: str,
    expected: str,
) -> None:
    assert normalize_path(raw_path) == expected


def test_parse_paths_filters_and_deduplicates() -> None:
    paths = parse_paths(
        [
            "",
            "   ",
            "# Comment",
            "/",
            "/admin",
            "admin",
            "//login",
            "contact",
        ]
    )

    assert paths == [
        "",
        "admin",
        "login",
        "contact",
    ]


def test_load_paths_from_local_file(
    tmp_path: Path,
) -> None:
    input_file = tmp_path / "subdomains.txt"

    input_file.write_text(
        "# Comment\n/admin\nadmin\n/login\n",
        encoding="utf-8",
    )

    paths = load_paths(
        str(input_file),
        user_agent="WebsitePathChecker/Test",
        remote_timeout_seconds=5.0,
        verify_tls=True,
        max_remote_size_bytes=1_024_000,
    )

    assert paths == ["admin", "login"]


def test_missing_local_file_raises_error(
    tmp_path: Path,
) -> None:
    missing_file = tmp_path / "missing.txt"

    with pytest.raises(PathListNotFoundError):
        load_paths(
            str(missing_file),
            user_agent="WebsitePathChecker/Test",
            remote_timeout_seconds=5.0,
            verify_tls=True,
            max_remote_size_bytes=1_024_000,
        )


@responses.activate
def test_load_paths_from_remote_url() -> None:
    source_url = "https://example.com/subdomains.txt"

    responses.add(
        responses.GET,
        source_url,
        status=200,
        body="# Comment\n/admin\nadmin\n/login\n",
        content_type="text/plain",
    )

    paths = load_paths(
        source_url,
        user_agent="WebsitePathChecker/Test",
        remote_timeout_seconds=5.0,
        verify_tls=True,
        max_remote_size_bytes=1_024_000,
    )

    assert paths == ["admin", "login"]


@responses.activate
def test_remote_http_error_raises_error() -> None:
    source_url = "https://example.com/missing.txt"

    responses.add(
        responses.GET,
        source_url,
        status=404,
    )

    with pytest.raises(RemotePathListError):
        load_paths(
            source_url,
            user_agent="WebsitePathChecker/Test",
            remote_timeout_seconds=5.0,
            verify_tls=True,
            max_remote_size_bytes=1_024_000,
        )


@responses.activate
def test_oversized_remote_file_is_rejected() -> None:
    source_url = "https://example.com/large.txt"

    responses.add(
        responses.GET,
        source_url,
        status=200,
        body=b"a" * 101,
        headers={"Content-Length": "101"},
    )

    with pytest.raises(RemotePathListTooLargeError):
        load_paths(
            source_url,
            user_agent="WebsitePathChecker/Test",
            remote_timeout_seconds=5.0,
            verify_tls=True,
            max_remote_size_bytes=100,
        )


@responses.activate
def test_remote_utf8_bom_is_supported() -> None:
    source_url = "https://example.com/subdomains.txt"

    responses.add(
        responses.GET,
        source_url,
        status=200,
        body=b"\xef\xbb\xbf/admin\n/login\n",
    )

    paths = load_paths(
        source_url,
        user_agent="WebsitePathChecker/Test",
        remote_timeout_seconds=5.0,
        verify_tls=True,
        max_remote_size_bytes=1_024_000,
    )

    assert paths == ["admin", "login"]