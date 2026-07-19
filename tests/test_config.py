

import pytest

from website_path_checker.config import ApplicationConfig


def test_valid_configuration_is_normalized() -> None:
    config = ApplicationConfig(
        base_url="  https://example.com/  ",
        list_source="  subdomains.txt  ",
        max_workers=10,
        timeout_seconds=5.0,
    )

    assert config.base_url == "https://example.com"
    assert config.list_source == "subdomains.txt"
    assert config.max_workers == 10
    assert config.timeout_seconds == 5.0


def test_remote_list_source_is_accepted() -> None:
    config = ApplicationConfig(
        base_url="https://example.com",
        list_source="https://example.com/subdomains.txt",
    )

    assert config.list_source == (
        "https://example.com/subdomains.txt"
    )


def test_windows_list_path_is_accepted() -> None:
    config = ApplicationConfig(
        base_url="https://example.com",
        list_source=r"Y:\folder\subdomains.txt",
    )

    assert config.list_source == r"Y:\folder\subdomains.txt"


@pytest.mark.parametrize(
    "base_url",
    [
        "",
        "example.com",
        "ftp://example.com",
        "https:///missing-host",
        "https://user:password@example.com",
        "https://example.com?value=1",
        "https://example.com#section",
    ],
)
def test_invalid_base_url_raises_value_error(
    base_url: str,
) -> None:
    with pytest.raises(ValueError):
        ApplicationConfig(base_url=base_url)


@pytest.mark.parametrize(
    "worker_count",
    [0, -1, 101],
)
def test_invalid_worker_count_raises_value_error(
    worker_count: int,
) -> None:
    with pytest.raises(ValueError):
        ApplicationConfig(
            base_url="https://example.com",
            max_workers=worker_count,
        )


@pytest.mark.parametrize(
    "timeout_seconds",
    [0.0, -1.0],
)
def test_invalid_request_timeout_raises_value_error(
    timeout_seconds: float,
) -> None:
    with pytest.raises(ValueError):
        ApplicationConfig(
            base_url="https://example.com",
            timeout_seconds=timeout_seconds,
        )


def test_empty_list_source_raises_value_error() -> None:
    with pytest.raises(ValueError):
        ApplicationConfig(
            base_url="https://example.com",
            list_source=" ",
        )


def test_invalid_remote_list_timeout_raises_value_error() -> None:
    with pytest.raises(ValueError):
        ApplicationConfig(
            base_url="https://example.com",
            remote_list_timeout_seconds=0,
        )


def test_invalid_remote_list_size_raises_value_error() -> None:
    with pytest.raises(ValueError):
        ApplicationConfig(
            base_url="https://example.com",
            max_remote_list_size_bytes=0,
        )