

from __future__ import annotations

from dataclasses import dataclass

from colorama import Fore, Style, init

from website_path_checker.models import (
    CheckResult,
    ResultCategory,
)


@dataclass(slots=True)
class ResultSummary:


    total: int = 0
    successful: int = 0
    redirections: int = 0
    client_errors: int = 0
    server_errors: int = 0
    network_errors: int = 0
    unknown: int = 0

    def add(self, result: CheckResult) -> None:


        self.total += 1

        match result.category:
            case ResultCategory.SUCCESS:
                self.successful += 1
            case ResultCategory.REDIRECTION:
                self.redirections += 1
            case ResultCategory.CLIENT_ERROR:
                self.client_errors += 1
            case ResultCategory.SERVER_ERROR:
                self.server_errors += 1
            case ResultCategory.NETWORK_ERROR:
                self.network_errors += 1
            case ResultCategory.UNKNOWN:
                self.unknown += 1


class ConsoleReporter:


    def __init__(self) -> None:
        init(autoreset=True)

    @staticmethod
    def print_authorization_notice() -> None:


        border = "=" * 80

        print(Fore.YELLOW + Style.BRIGHT + border)
        print(
            Fore.YELLOW
            + Style.BRIGHT
            + "AUTHORIZED USE ONLY"
        )
        print(
            Fore.YELLOW
            + "Only use this program against systems for which you have "
            + "explicit permission to perform automated checks."
        )
        print(Fore.YELLOW + Style.BRIGHT + border)
        print()

    @staticmethod
    def print_start_information(
        *,
        base_url: str,
        path_count: int,
        worker_count: int,
        timeout_seconds: float,
    ) -> None:


        print(Style.BRIGHT + "Website Path Checker")
        print(f"Base URL:       {base_url}")
        print(f"Unique paths:   {path_count}")
        print(f"Workers:        {worker_count}")
        print(f"Timeout:        {timeout_seconds:g} seconds")
        print("-" * 80)

    @staticmethod
    def print_result(result: CheckResult) -> None:


        duration = ConsoleReporter._format_duration(
            result.response_time_ms
        )

        if result.category is ResultCategory.NETWORK_ERROR:
            error_message = (
                result.error_message or "Unknown network error"
            )

            print(
                f"{Fore.RED}[NETWORK ERROR]{Style.RESET_ALL} "
                f"{result.method.value:<4} "
                f"{result.task.url} "
                f"({duration}) - {error_message}"
            )
            return

        status_code = result.status_code or 0
        status_color = ConsoleReporter._category_color(
            result.category
        )

        output = (
            f"{status_color}[{status_code}]"
            f"{Style.RESET_ALL} "
            f"{result.method.value:<4} "
            f"{result.task.url} "
            f"({duration})"
        )

        if result.category is ResultCategory.REDIRECTION:
            redirect_target = (
                result.redirect_target or "No Location header"
            )

            output += (
                f" -> {Fore.CYAN}{redirect_target}"
                f"{Style.RESET_ALL}"
            )

        print(output)

    @staticmethod
    def print_summary(summary: ResultSummary) -> None:


        print("-" * 80)
        print(Style.BRIGHT + "Summary")
        print(f"Checked:          {summary.total}")
        print(
            f"{Fore.GREEN}Successful:       "
            f"{summary.successful}"
        )
        print(
            f"{Fore.CYAN}Redirections:     "
            f"{summary.redirections}"
        )
        print(
            f"{Fore.YELLOW}Client errors:    "
            f"{summary.client_errors}"
        )
        print(
            f"{Fore.RED}Server errors:    "
            f"{summary.server_errors}"
        )
        print(
            f"{Fore.RED}Network errors:   "
            f"{summary.network_errors}"
        )

        if summary.unknown:
            print(
                f"{Fore.MAGENTA}Unknown:          "
                f"{summary.unknown}"
            )

    @staticmethod
    def print_error(message: str) -> None:


        print(
            f"{Fore.RED}{Style.BRIGHT}Error: "
            f"{Style.RESET_ALL}{message}"
        )

    @staticmethod
    def print_warning(message: str) -> None:


        print(
            f"{Fore.YELLOW}{Style.BRIGHT}Warning: "
            f"{Style.RESET_ALL}{message}"
        )

    @staticmethod
    def print_information(message: str) -> None:


        print(
            f"{Fore.CYAN}{Style.BRIGHT}Info: "
            f"{Style.RESET_ALL}{message}"
        )

    @staticmethod
    def _format_duration(
        response_time_ms: float | None,
    ) -> str:


        if response_time_ms is None:
            return "n/a"

        return f"{response_time_ms:.0f} ms"

    @staticmethod
    def _category_color(category: ResultCategory) -> str:


        colors = {
            ResultCategory.SUCCESS: Fore.GREEN,
            ResultCategory.REDIRECTION: Fore.CYAN,
            ResultCategory.CLIENT_ERROR: Fore.YELLOW,
            ResultCategory.SERVER_ERROR: Fore.RED,
            ResultCategory.NETWORK_ERROR: Fore.RED,
            ResultCategory.UNKNOWN: Fore.MAGENTA,
        }

        return colors[category]