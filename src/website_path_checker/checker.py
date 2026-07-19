from __future__ import annotations

import threading
from time import perf_counter
from urllib.parse import urljoin

import requests
from requests import Response, Session
from requests.adapters import HTTPAdapter

from website_path_checker.config import ApplicationConfig
from website_path_checker.models import (
    CheckResult,
    CheckTask,
    RequestMethod,
    ResultCategory,
)


class WebsitePathChecker:


    def __init__(self, config: ApplicationConfig) -> None:
        self._config = config
        self._thread_local = threading.local()

    def create_task(self, path: str) -> CheckTask:


        normalized_path = path.lstrip("/")

        if normalized_path:
            target_url = f"{self._config.base_url}/{normalized_path}"
        else:
            target_url = f"{self._config.base_url}/"

        return CheckTask(
            path=normalized_path,
            url=target_url,
        )

    def check(self, task: CheckTask) -> CheckResult:


        started_at = perf_counter()
        request_method = RequestMethod.HEAD

        try:
            response = self._send_request(
                method=RequestMethod.HEAD,
                url=task.url,
            )

            if response.status_code == 405:
                response.close()
                request_method = RequestMethod.GET

                response = self._send_request(
                    method=RequestMethod.GET,
                    url=task.url,
                )

            response_time_ms = self._elapsed_milliseconds(started_at)

            try:
                return self._create_http_result(
                    task=task,
                    response=response,
                    method=request_method,
                    response_time_ms=response_time_ms,
                )
            finally:
                response.close()

        except requests.Timeout:
            return self._create_network_error_result(
                task=task,
                method=request_method,
                started_at=started_at,
                message=(
                    f"{self._config.timeout_seconds:g} seconds."
                ),
            )

        except requests.SSLError as error:
            return self._create_network_error_result(
                task=task,
                method=request_method,
                started_at=started_at,
                message=f"TLS certificate validation failed: {error}",
            )

        except requests.ConnectionError as error:
            return self._create_network_error_result(
                task=task,
                method=request_method,
                started_at=started_at,
                message=f"Connection failed: {error}",
            )

        except requests.RequestException as error:
            return self._create_network_error_result(
                task=task,
                method=request_method,
                started_at=started_at,
                message=f"HTTP request failed: {error}",
            )

    def _send_request(
        self,
        *,
        method: RequestMethod,
        url: str,
    ) -> Response:

        session = self._get_session()

        return session.request(
            method=method.value,
            url=url,
            allow_redirects=False,
            timeout=self._config.timeout_seconds,
            verify=self._config.verify_tls,
            stream=method is RequestMethod.GET,
        )

    def _get_session(self) -> Session:

        session: Session | None = getattr(
            self._thread_local,
            "session",
            None,
        )

        if session is None:
            session = self._create_session()
            self._thread_local.session = session

        return session

    def _create_session(self) -> Session:

        session = requests.Session()

        session.headers.update(
            {
                "User-Agent": self._config.user_agent,
                "Accept": "*/*",
            }
        )

        adapter = HTTPAdapter(
            pool_connections=1,
            pool_maxsize=1,
            max_retries=0,
            pool_block=True,
        )

        session.mount("http://", adapter)
        session.mount("https://", adapter)

        return session

    @staticmethod
    def _create_http_result(
        *,
        task: CheckTask,
        response: Response,
        method: RequestMethod,
        response_time_ms: float,
    ) -> CheckResult:

        category = WebsitePathChecker._categorize_status_code(
            response.status_code
        )

        redirect_target: str | None = None

        if category is ResultCategory.REDIRECTION:
            location_header = response.headers.get("Location")

            if location_header:
                redirect_target = urljoin(
                    task.url,
                    location_header,
                )

        return CheckResult(
            task=task,
            method=method,
            category=category,
            status_code=response.status_code,
            redirect_target=redirect_target,
            response_time_ms=response_time_ms,
        )

    @staticmethod
    def _create_network_error_result(
        *,
        task: CheckTask,
        method: RequestMethod,
        started_at: float,
        message: str,
    ) -> CheckResult:

        return CheckResult(
            task=task,
            method=method,
            category=ResultCategory.NETWORK_ERROR,
            response_time_ms=WebsitePathChecker._elapsed_milliseconds(
                started_at
            ),
            error_message=message,
        )

    @staticmethod
    def _categorize_status_code(
        status_code: int,
    ) -> ResultCategory:

        if 200 <= status_code < 300:
            return ResultCategory.SUCCESS

        if 300 <= status_code < 400:
            return ResultCategory.REDIRECTION

        if 400 <= status_code < 500:
            return ResultCategory.CLIENT_ERROR

        if 500 <= status_code < 600:
            return ResultCategory.SERVER_ERROR

        return ResultCategory.UNKNOWN

    @staticmethod
    def _elapsed_milliseconds(started_at: float) -> float:

        return (perf_counter() - started_at) * 1_000