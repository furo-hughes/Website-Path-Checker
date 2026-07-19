

from __future__ import annotations

import argparse
from collections.abc import Sequence

from website_path_checker.checker import WebsitePathChecker
from website_path_checker.config import (
    DEFAULT_LIST_SOURCE,
    DEFAULT_MAX_WORKERS,
    DEFAULT_TIMEOUT_SECONDS,
    ApplicationConfig,
)
from website_path_checker.console import ConsoleReporter
from website_path_checker.path_loader import (
    PathListError,
    is_remote_source,
    load_paths,
)
from website_path_checker.runner import CheckRunner


EXIT_SUCCESS = 0
EXIT_LIST_ERROR = 1
EXIT_ARGUMENT_ERROR = 2
EXIT_NETWORK_ERROR = 3


def create_argument_parser() -> argparse.ArgumentParser:


    parser = argparse.ArgumentParser(
        prog="website-path-checker",
        description=(
            "Check website paths concurrently using HEAD requests "
            "with an automatic GET fallback for HTTP 405 responses."
        ),
        allow_abbrev=False,
    )

    parser.add_argument(
        "-url",
        required=True,
        metavar="URL",
        help=(
            "Required base URL, for example "
            "-url=https://testwebsite.de/"
        ),
    )

    parser.add_argument(
        "-list",
        default=DEFAULT_LIST_SOURCE,
        metavar="FILE_OR_URL",
        help=(
            "Optional local UTF-8 file or HTTP/HTTPS text file containing "
            "paths. Default: subdomains.txt"
        ),
    )

    parser.add_argument(
        "--workers",
        type=int,
        default=DEFAULT_MAX_WORKERS,
        metavar="COUNT",
        help=(
            "Maximum number of concurrent workers. "
            f"Default: {DEFAULT_MAX_WORKERS}"
        ),
    )

    parser.add_argument(
        "--timeout",
        type=float,
        default=DEFAULT_TIMEOUT_SECONDS,
        metavar="SECONDS",
        help=(
            "Timeout for each website request. "
            f"Default: {DEFAULT_TIMEOUT_SECONDS:g} seconds"
        ),
    )

    parser.add_argument(
        "--no-tls-verification",
        action="store_true",
        help=(
            "Disable TLS certificate validation. "
            "Use only in controlled environments."
        ),
    )

    return parser


def main(arguments: Sequence[str] | None = None) -> int:


    reporter = ConsoleReporter()
    reporter.print_authorization_notice()

    parser = create_argument_parser()
    parsed_arguments = parser.parse_args(arguments)

    try:
        config = ApplicationConfig(
            base_url=parsed_arguments.url,
            list_source=parsed_arguments.list,
            max_workers=parsed_arguments.workers,
            timeout_seconds=parsed_arguments.timeout,
            verify_tls=not parsed_arguments.no_tls_verification,
        )
    except ValueError as error:
        reporter.print_error(str(error))
        return EXIT_ARGUMENT_ERROR

    if not config.verify_tls:
        reporter.print_warning(
            "TLS certificate verification is disabled."
        )

    try:
        paths = load_paths(
            config.list_source,
            user_agent=config.user_agent,
            remote_timeout_seconds=(
                config.remote_list_timeout_seconds
            ),
            verify_tls=config.verify_tls,
            max_remote_size_bytes=(
                config.max_remote_list_size_bytes
            ),
        )
    except PathListError as error:
        reporter.print_error(str(error))
        return EXIT_LIST_ERROR

    if not paths:
        reporter.print_warning(
            "The selected path list does not contain any valid entries."
        )
        return EXIT_SUCCESS

    reporter.print_start_information(
        base_url=config.base_url,
        path_count=len(paths),
        worker_count=config.max_workers,
        timeout_seconds=config.timeout_seconds,
    )

    _print_list_source_information(
        reporter=reporter,
        list_source=config.list_source,
    )

    checker = WebsitePathChecker(config)

    runner = CheckRunner(
        checker=checker,
        reporter=reporter,
        max_workers=config.max_workers,
    )

    summary = runner.run(paths)
    reporter.print_summary(summary)

    if summary.network_errors > 0:
        return EXIT_NETWORK_ERROR

    return EXIT_SUCCESS


def _print_list_source_information(
    *,
    reporter: ConsoleReporter,
    list_source: str,
) -> None:


    source_type = (
        "remote URL"
        if is_remote_source(list_source)
        else "local file"
    )

    reporter.print_information(
        f"Path-list source ({source_type}): {list_source}"
    )