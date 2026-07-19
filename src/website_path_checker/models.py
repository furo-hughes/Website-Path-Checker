

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class RequestMethod(str, Enum):


    HEAD = "HEAD"
    GET = "GET"


class ResultCategory(str, Enum):


    SUCCESS = "success"
    REDIRECTION = "redirection"
    CLIENT_ERROR = "client_error"
    SERVER_ERROR = "server_error"
    NETWORK_ERROR = "network_error"
    UNKNOWN = "unknown"


@dataclass(frozen=True, slots=True)
class CheckTask:


    path: str
    url: str


@dataclass(frozen=True, slots=True)
class CheckResult:


    task: CheckTask
    method: RequestMethod
    category: ResultCategory
    status_code: int | None = None
    redirect_target: str | None = None
    response_time_ms: float | None = None
    error_message: str | None = None

    @property
    def received_http_response(self) -> bool:


        return self.status_code is not None

    @property
    def is_successful(self) -> bool:


        return self.category is ResultCategory.SUCCESS

    @property
    def is_redirection(self) -> bool:


        return self.category is ResultCategory.REDIRECTION

    @property
    def has_network_error(self) -> bool:


        return self.category is ResultCategory.NETWORK_ERROR