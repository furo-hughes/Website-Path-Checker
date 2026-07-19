

from __future__ import annotations

from dataclasses import dataclass, field

from website_path_checker.console import ResultSummary
from website_path_checker.models import (
    CheckResult,
    CheckTask,
    RequestMethod,
    ResultCategory,
)
from website_path_checker.runner import CheckRunner


class FakeChecker:


    @staticmethod
    def create_task(path: str) -> CheckTask:
        return CheckTask(
            path=path,
            url=f"https://example.com/{path}",
        )

    @staticmethod
    def check(task: CheckTask) -> CheckResult:
        return CheckResult(
            task=task,
            method=RequestMethod.HEAD,
            category=ResultCategory.SUCCESS,
            status_code=200,
            response_time_ms=10.0,
        )


class FailingChecker:


    @staticmethod
    def create_task(path: str) -> CheckTask:
        return CheckTask(
            path=path,
            url=f"https://example.com/{path}",
        )

    @staticmethod
    def check(task: CheckTask) -> CheckResult:
        del task
        raise RuntimeError("Unexpected failure")


@dataclass
class RecordingReporter:


    results: list[CheckResult] = field(default_factory=list)

    def print_result(self, result: CheckResult) -> None:
        self.results.append(result)


def test_runner_processes_all_paths() -> None:
    reporter = RecordingReporter()

    runner = CheckRunner(
        checker=FakeChecker(),  
        reporter=reporter,  
        max_workers=3,
    )

    summary = runner.run(
        ["admin", "login", "contact"]
    )

    assert isinstance(summary, ResultSummary)
    assert summary.total == 3
    assert summary.successful == 3
    assert summary.network_errors == 0
    assert len(reporter.results) == 3


def test_runner_handles_empty_path_collection() -> None:
    reporter = RecordingReporter()

    runner = CheckRunner(
        checker=FakeChecker(),  
        reporter=reporter,  
        max_workers=3,
    )

    summary = runner.run([])

    assert summary.total == 0
    assert reporter.results == []


def test_runner_converts_unexpected_worker_failure() -> None:
    reporter = RecordingReporter()

    runner = CheckRunner(
        checker=FailingChecker(),  
        reporter=reporter,  
        max_workers=1,
    )

    summary = runner.run(["broken"])

    assert summary.total == 1
    assert summary.network_errors == 1
    assert len(reporter.results) == 1

    result = reporter.results[0]

    assert result.category is ResultCategory.NETWORK_ERROR
    assert result.error_message is not None
    assert "Unexpected worker failure" in result.error_message