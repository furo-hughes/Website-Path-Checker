

from __future__ import annotations

from pathlib import Path

import pytest

from website_path_checker.cli import create_argument_parser


def test_url_argument_is_required() -> None:
    parser = create_argument_parser()

    with pytest.raises(SystemExit) as error:
        parser.parse_args([])

    assert error.value.code == 2


def test_url_argument_with_equals_syntax() -> None:
    parser = create_argument_parser()

    arguments = parser.parse_args(
        ["-url=https://testwebsite.de/"]
    )

    assert arguments.url == "https://testwebsite.de/"
    assert arguments.list == "subdomains.txt"


def test_url_argument_with_separate_value() -> None:
    parser = create_argument_parser()

    arguments = parser.parse_args(
        [
            "-url",
            "https://testwebsite.de/",
        ]
    )

    assert arguments.url == "https://testwebsite.de/"


def test_local_list_argument_is_parsed() -> None:
    parser = create_argument_parser()

    arguments = parser.parse_args(
        [
            "-url=https://testwebsite.de/",
            r"-list=Y:\folder\subdomains.txt",
        ]
    )

    assert arguments.list == r"Y:\folder\subdomains.txt"


def test_remote_list_argument_is_parsed() -> None:
    parser = create_argument_parser()
    remote_url = "https://example.com/subdomains.txt"

    arguments = parser.parse_args(
        [
            "-url=https://testwebsite.de/",
            f"-list={remote_url}",
        ]
    )

    assert arguments.list == remote_url


def test_list_argument_accepts_separate_path(
    tmp_path: Path,
) -> None:
    parser = create_argument_parser()
    input_file = tmp_path / "subdomains.txt"

    arguments = parser.parse_args(
        [
            "-url",
            "https://testwebsite.de/",
            "-list",
            str(input_file),
        ]
    )

    assert arguments.list == str(input_file)


def test_argument_abbreviation_is_disabled() -> None:
    parser = create_argument_parser()

    with pytest.raises(SystemExit) as error:
        parser.parse_args(
            [
                "-u=https://example.com",
            ]
        )

    assert error.value.code == 2