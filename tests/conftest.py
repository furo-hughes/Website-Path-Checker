

from __future__ import annotations

from collections.abc import Iterator

import pytest

from website_path_checker.config import ApplicationConfig


@pytest.fixture
def application_config() -> ApplicationConfig:


    return ApplicationConfig(
        base_url="https://example.com/",
        list_source="subdomains.txt",
        max_workers=10,
        timeout_seconds=5.0,
        user_agent="WebsitePathChecker/Test",
        verify_tls=True,
    )


@pytest.fixture
def temporary_environment(
    monkeypatch: pytest.MonkeyPatch,
) -> Iterator[None]:


    monkeypatch.delenv("HTTP_PROXY", raising=False)
    monkeypatch.delenv("HTTPS_PROXY", raising=False)

    yield