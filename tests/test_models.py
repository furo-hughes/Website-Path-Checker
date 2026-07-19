

from website_path_checker.models import (
    CheckResult,
    CheckTask,
    RequestMethod,
    ResultCategory,
)


def test_check_task_stores_path_and_url() -> None:
    task = CheckTask(
        path="admin",
        url="https://example.com/admin",
    )

    assert task.path == "admin"
    assert task.url == "https://example.com/admin"


def test_success_result_properties() -> None:
    task = CheckTask(
        path="admin",
        url="https://example.com/admin",
    )

    result = CheckResult(
        task=task,
        method=RequestMethod.HEAD,
        category=ResultCategory.SUCCESS,
        status_code=200,
    )

    assert result.received_http_response is True
    assert result.is_successful is True
    assert result.is_redirection is False
    assert result.has_network_error is False


def test_network_error_properties() -> None:
    task = CheckTask(
        path="offline",
        url="https://example.com/offline",
    )

    result = CheckResult(
        task=task,
        method=RequestMethod.HEAD,
        category=ResultCategory.NETWORK_ERROR,
        error_message="Connection failed",
    )

    assert result.received_http_response is False
    assert result.is_successful is False
    assert result.is_redirection is False
    assert result.has_network_error is True


def test_redirection_property() -> None:
    task = CheckTask(
        path="old",
        url="https://example.com/old",
    )

    result = CheckResult(
        task=task,
        method=RequestMethod.HEAD,
        category=ResultCategory.REDIRECTION,
        status_code=301,
        redirect_target="https://example.com/new",
    )

    assert result.received_http_response is True
    assert result.is_redirection is True