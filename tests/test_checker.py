

from __future__ import annotations

import requests
import responses

from website_path_checker.checker import WebsitePathChecker
from website_path_checker.config import ApplicationConfig
from website_path_checker.models import (
    RequestMethod,
    ResultCategory,
)


def create_checker() -> WebsitePathChecker:


    return WebsitePathChecker(
        ApplicationConfig(
            base_url="https://example.com/",
            list_source="subdomains.txt",
            timeout_seconds=5.0,
            user_agent="WebsitePathChecker/Test",
        )
    )


def test_create_task_for_regular_path() -> None:
    checker = create_checker()

    task = checker.create_task("/admin/users")

    assert task.path == "admin/users"
    assert task.url == "https://example.com/admin/users"


def test_create_task_for_root_path() -> None:
    checker = create_checker()

    task = checker.create_task("")

    assert task.path == ""
    assert task.url == "https://example.com/"


@responses.activate
def test_successful_head_request() -> None:
    responses.add(
        responses.HEAD,
        "https://example.com/admin",
        status=200,
    )

    checker = create_checker()
    task = checker.create_task("admin")
    result = checker.check(task)

    assert result.status_code == 200
    assert result.method is RequestMethod.HEAD
    assert result.category is ResultCategory.SUCCESS
    assert result.error_message is None
    assert result.response_time_ms is not None
    assert len(responses.calls) == 1


@responses.activate
def test_head_405_falls_back_to_get() -> None:
    responses.add(
        responses.HEAD,
        "https://example.com/api",
        status=405,
    )

    responses.add(
        responses.GET,
        "https://example.com/api",
        status=200,
        body="API response",
    )

    checker = create_checker()
    task = checker.create_task("api")
    result = checker.check(task)

    assert result.status_code == 200
    assert result.method is RequestMethod.GET
    assert result.category is ResultCategory.SUCCESS
    assert len(responses.calls) == 2
    assert responses.calls[0].request.method == "HEAD"
    assert responses.calls[1].request.method == "GET"


@responses.activate
def test_redirect_is_not_followed() -> None:
    responses.add(
        responses.HEAD,
        "https://example.com/old",
        status=301,
        headers={"Location": "/new"},
    )

    checker = create_checker()
    task = checker.create_task("old")
    result = checker.check(task)

    assert result.status_code == 301
    assert result.category is ResultCategory.REDIRECTION
    assert result.redirect_target == "https://example.com/new"
    assert len(responses.calls) == 1


@responses.activate
def test_absolute_redirect_target_is_preserved() -> None:
    responses.add(
        responses.HEAD,
        "https://example.com/old",
        status=302,
        headers={
            "Location": "https://other.example.com/new"
        },
    )

    checker = create_checker()
    result = checker.check(
        checker.create_task("old")
    )

    assert result.redirect_target == (
        "https://other.example.com/new"
    )


@responses.activate
def test_redirect_without_location_header() -> None:
    responses.add(
        responses.HEAD,
        "https://example.com/old",
        status=302,
    )

    checker = create_checker()
    result = checker.check(
        checker.create_task("old")
    )

    assert result.category is ResultCategory.REDIRECTION
    assert result.redirect_target is None


@responses.activate
def test_client_error_is_categorized() -> None:
    responses.add(
        responses.HEAD,
        "https://example.com/missing",
        status=404,
    )

    checker = create_checker()
    result = checker.check(
        checker.create_task("missing")
    )

    assert result.status_code == 404
    assert result.category is ResultCategory.CLIENT_ERROR


@responses.activate
def test_server_error_is_categorized() -> None:
    responses.add(
        responses.HEAD,
        "https://example.com/error",
        status=503,
    )

    checker = create_checker()
    result = checker.check(
        checker.create_task("error")
    )

    assert result.status_code == 503
    assert result.category is ResultCategory.SERVER_ERROR


@responses.activate
def test_timeout_returns_network_error() -> None:
    responses.add(
        responses.HEAD,
        "https://example.com/slow",
        body=requests.Timeout("Request timeout"),
    )

    checker = create_checker()
    result = checker.check(
        checker.create_task("slow")
    )

    assert result.status_code is None
    assert result.category is ResultCategory.NETWORK_ERROR
    assert result.error_message is not None
    assert "timed out" in result.error_message.lower()


@responses.activate
def test_tls_error_returns_network_error() -> None:
    responses.add(
        responses.HEAD,
        "https://example.com/secure",
        body=requests.SSLError("Certificate error"),
    )

    checker = create_checker()
    result = checker.check(
        checker.create_task("secure")
    )

    assert result.category is ResultCategory.NETWORK_ERROR
    assert result.error_message is not None
    assert "tls" in result.error_message.lower()


@responses.activate
def test_connection_error_returns_network_error() -> None:
    responses.add(
        responses.HEAD,
        "https://example.com/offline",
        body=requests.ConnectionError("Connection refused"),
    )

    checker = create_checker()
    result = checker.check(
        checker.create_task("offline")
    )

    assert result.category is ResultCategory.NETWORK_ERROR
    assert result.error_message is not None
    assert "connection failed" in result.error_message.lower()


@responses.activate
def test_generic_request_error_returns_network_error() -> None:
    responses.add(
        responses.HEAD,
        "https://example.com/broken",
        body=requests.RequestException("Request failed"),
    )

    checker = create_checker()
    result = checker.check(
        checker.create_task("broken")
    )

    assert result.category is ResultCategory.NETWORK_ERROR
    assert result.error_message is not None
    assert "http request failed" in result.error_message.lower()


def test_status_code_categorization() -> None:
    categorize = WebsitePathChecker._categorize_status_code

    assert categorize(200) is ResultCategory.SUCCESS
    assert categorize(299) is ResultCategory.SUCCESS
    assert categorize(301) is ResultCategory.REDIRECTION
    assert categorize(404) is ResultCategory.CLIENT_ERROR
    assert categorize(500) is ResultCategory.SERVER_ERROR
    assert categorize(199) is ResultCategory.UNKNOWN
    assert categorize(600) is ResultCategory.UNKNOWN