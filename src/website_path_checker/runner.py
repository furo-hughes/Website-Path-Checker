

from __future__ import annotations

from collections.abc import Iterable
from concurrent.futures import (
    Future,
    ThreadPoolExecutor,
    as_completed,
)

from website_path_checker.checker import WebsitePathChecker
from website_path_checker.console import (
    ConsoleReporter,
    ResultSummary,
)
from website_path_checker.models import CheckResult, CheckTask


class CheckRunner:


    def __init__(
        self,
        *,
        checker: WebsitePathChecker,
        reporter: ConsoleReporter,
        max_workers: int,
    ) -> None:
        self._checker = checker
        self._reporter = reporter
        self._max_workers = max_workers

    def run(self, paths: Iterable[str]) -> ResultSummary:


        tasks = [
            self._checker.create_task(path)
            for path in paths
        ]

        summary = ResultSummary()

        if not tasks:
            return summary

        with ThreadPoolExecutor(
            max_workers=self._max_workers,
            thread_name_prefix="website-path-checker",
        ) as executor:
            future_to_task = self._submit_tasks(
                executor=executor,
                tasks=tasks,
            )

            for future in as_completed(future_to_task):
                task = future_to_task[future]
                result = self._resolve_future(
                    future=future,
                    task=task,
                )

                summary.add(result)
                self._reporter.print_result(result)

        return summary

    def _submit_tasks(
        self,
        *,
        executor: ThreadPoolExecutor,
        tasks: list[CheckTask],
    ) -> dict[Future[CheckResult], CheckTask]:


        return {
            executor.submit(self._checker.check, task): task
            for task in tasks
        }

    @staticmethod
    def _resolve_future(
        *,
        future: Future[CheckResult],
        task: CheckTask,
    ) -> CheckResult:


        try:
            return future.result()
        except Exception as error:
            from website_path_checker.models import (
                RequestMethod,
                ResultCategory,
            )

            return CheckResult(
                task=task,
                method=RequestMethod.HEAD,
                category=ResultCategory.NETWORK_ERROR,
                error_message=f"Unexpected worker failure: {error}",
            )