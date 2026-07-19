

from website_path_checker.console import (
    ConsoleReporter,
    ResultSummary,
)
from website_path_checker.models import (
    CheckResult,
    CheckTask,
    RequestMethod,
    ResultCategory,
)


def create_result(
    category: ResultCategory,
    *,
    status_code: int | None = None,
    redirect_target: str | None = None,
    error_message: str | None = None,
) -> CheckResult:


    return CheckResult(
        task=CheckTask(
            path="test",
            url="https://example.com/test",
        ),
        method=RequestMethod.HEAD,
        category=category,
        status_code=status_code,
        redirect_target=redirect_target,
        response_time_ms=12.5,
        error_message=error_message,
    )


def test_summary_counts_all_categories() -> None:
    summary = ResultSummary()

    summary.add(
        create_result(
            ResultCategory.SUCCESS,
            status_code=200,
        )
    )
    summary.add(
        create_result(
            ResultCategory.REDIRECTION,
            status_code=301,
        )
    )
    summary.add(
        create_result(
            ResultCategory.CLIENT_ERROR,
            status_code=404,
        )
    )
    summary.add(
        create_result(
            ResultCategory.SERVER_ERROR,
            status_code=500,
        )
    )
    summary.add(
        create_result(
            ResultCategory.NETWORK_ERROR,
            error_message="Connection failed",
        )
    )
    summary.add(
        create_result(
            ResultCategory.UNKNOWN,
            status_code=199,
        )
    )

    assert summary.total == 6
    assert summary.successful == 1
    assert summary.redirections == 1
    assert summary.client_errors == 1
    assert summary.server_errors == 1
    assert summary.network_errors == 1
    assert summary.unknown == 1


def test_print_success_result(
    capsys: object,
) -> None:
    reporter = ConsoleReporter()

    reporter.print_result(
        create_result(
            ResultCategory.SUCCESS,
            status_code=200,
        )
    )

    captured = capsys.readouterr()  

    assert "[200]" in captured.out
    assert "HEAD" in captured.out
    assert "https://example.com/test" in captured.out


def test_print_redirection_result(
    capsys: object,
) -> None:
    reporter = ConsoleReporter()

    reporter.print_result(
        create_result(
            ResultCategory.REDIRECTION,
            status_code=301,
            redirect_target="https://example.com/new",
        )
    )

    captured = capsys.readouterr()  

    assert "[301]" in captured.out
    assert "https://example.com/new" in captured.out


def test_print_network_error(
    capsys: object,
) -> None:
    reporter = ConsoleReporter()

    reporter.print_result(
        create_result(
            ResultCategory.NETWORK_ERROR,
            error_message="Connection failed",
        )
    )

    captured = capsys.readouterr()  

    assert "NETWORK ERROR" in captured.out
    assert "Connection failed" in captured.out


def test_print_authorization_notice(
    capsys: object,
) -> None:
    reporter = ConsoleReporter()

    reporter.print_authorization_notice()

    captured = capsys.readouterr()  

    assert "AUTHORIZED USE ONLY" in captured.out
    assert "explicit permission" in captured.out


def test_format_duration() -> None:
    assert ConsoleReporter._format_duration(None) == "n/a"
    assert ConsoleReporter._format_duration(12.6) == "13 ms"