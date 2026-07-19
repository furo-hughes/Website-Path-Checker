

from __future__ import annotations

from dataclasses import dataclass
from urllib.parse import urlsplit


DEFAULT_LIST_SOURCE = "subdomains.txt"
DEFAULT_MAX_WORKERS = 10
DEFAULT_TIMEOUT_SECONDS = 5.0
DEFAULT_USER_AGENT = "WebsitePathChecker/1.1"
DEFAULT_REMOTE_LIST_TIMEOUT_SECONDS = 10.0
DEFAULT_MAX_REMOTE_LIST_SIZE_BYTES = 5 * 1024 * 1024


@dataclass(frozen=True, slots=True)
class ApplicationConfig:


    base_url: str
    list_source: str = DEFAULT_LIST_SOURCE
    max_workers: int = DEFAULT_MAX_WORKERS
    timeout_seconds: float = DEFAULT_TIMEOUT_SECONDS
    user_agent: str = DEFAULT_USER_AGENT
    verify_tls: bool = True
    remote_list_timeout_seconds: float = (
        DEFAULT_REMOTE_LIST_TIMEOUT_SECONDS
    )
    max_remote_list_size_bytes: int = (
        DEFAULT_MAX_REMOTE_LIST_SIZE_BYTES
    )

    def __post_init__(self) -> None:
        normalized_base_url = self.base_url.strip().rstrip("/")
        normalized_list_source = self.list_source.strip()

        object.__setattr__(self, "base_url", normalized_base_url)
        object.__setattr__(self, "list_source", normalized_list_source)

        self._validate_base_url()
        self._validate_list_source()
        self._validate_worker_count()
        self._validate_request_timeout()
        self._validate_remote_list_timeout()
        self._validate_remote_list_size()

    def _validate_base_url(self) -> None:
        parsed_url = urlsplit(self.base_url)

        if parsed_url.scheme not in {"http", "https"}:
            raise ValueError(
                "The URL provided through -url must use HTTP or HTTPS."
            )

        if not parsed_url.netloc:
            raise ValueError(
                "The URL provided through -url must contain a valid hostname."
            )

        if parsed_url.username or parsed_url.password:
            raise ValueError(
                "The base URL must not contain embedded credentials."
            )

        if parsed_url.query:
            raise ValueError(
                "The base URL must not contain a query string."
            )

        if parsed_url.fragment:
            raise ValueError(
                "The base URL must not contain a fragment."
            )

    def _validate_list_source(self) -> None:
        if not self.list_source:
            raise ValueError(
                "The list source must not be empty."
            )

    def _validate_worker_count(self) -> None:
        if not 1 <= self.max_workers <= 100:
            raise ValueError(
                "The worker count must be between 1 and 100."
            )

    def _validate_request_timeout(self) -> None:
        if self.timeout_seconds <= 0:
            raise ValueError(
                "The request timeout must be greater than zero."
            )

    def _validate_remote_list_timeout(self) -> None:
        if self.remote_list_timeout_seconds <= 0:
            raise ValueError(
                "The remote list timeout must be greater than zero."
            )

    def _validate_remote_list_size(self) -> None:
        if self.max_remote_list_size_bytes <= 0:
            raise ValueError(
                "The maximum remote list size must be greater than zero."
            )