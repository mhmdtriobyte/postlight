"""HTTP request handler for Postlight API - adapted for FastAPI backend."""

import json
import re
import time
from datetime import datetime
from typing import Dict, Optional

import requests
from requests.exceptions import (
    ConnectionError,
    HTTPError,
    RequestException,
    Timeout,
)

from .models import RequestModel, ResponseModel, HeaderModel, QueryParamModel

# Regex pattern for variable substitution: matches {{variableName}}
VARIABLE_PATTERN = re.compile(r"\{\{(\w+)\}\}")

# Default timeout for requests in seconds
DEFAULT_TIMEOUT = 30

# HTTP status text mapping for common status codes
HTTP_STATUS_TEXT = {
    100: "Continue",
    101: "Switching Protocols",
    200: "OK",
    201: "Created",
    202: "Accepted",
    204: "No Content",
    301: "Moved Permanently",
    302: "Found",
    304: "Not Modified",
    400: "Bad Request",
    401: "Unauthorized",
    403: "Forbidden",
    404: "Not Found",
    405: "Method Not Allowed",
    408: "Request Timeout",
    409: "Conflict",
    422: "Unprocessable Entity",
    429: "Too Many Requests",
    500: "Internal Server Error",
    501: "Not Implemented",
    502: "Bad Gateway",
    503: "Service Unavailable",
    504: "Gateway Timeout",
}


def substitute_variables(text: str, variables: Dict[str, str]) -> str:
    """Replace {{variable}} patterns in text with values from variables dict."""
    if not text or not variables:
        return text

    def replace_match(match: re.Match) -> str:
        variable_name = match.group(1)
        return variables.get(variable_name, match.group(0))

    return VARIABLE_PATTERN.sub(replace_match, text)


def _build_headers(headers: list[HeaderModel], variables: Dict[str, str]) -> Dict[str, str]:
    """Build headers dictionary from Header objects."""
    result = {}
    for header in headers:
        if header.enabled and header.key:
            key = substitute_variables(header.key, variables)
            value = substitute_variables(header.value, variables)
            result[key] = value
    return result


def _build_params(params: list[QueryParamModel], variables: Dict[str, str]) -> Dict[str, str]:
    """Build query parameters dictionary from QueryParam objects."""
    result = {}
    for param in params:
        if param.enabled and param.key:
            key = substitute_variables(param.key, variables)
            value = substitute_variables(param.value, variables)
            result[key] = value
    return result


def _prepare_body(body, headers: Dict[str, str], variables: Dict[str, str]):
    """Prepare request body based on content type."""
    data = None
    json_data = None
    form_data = None

    if body.content_type == "none" or not body.content:
        return None, None, None, headers

    content = substitute_variables(body.content, variables)

    if body.content_type == "json":
        try:
            json_data = json.loads(content)
        except json.JSONDecodeError:
            data = content
            if "Content-Type" not in headers:
                headers["Content-Type"] = "application/json"

    elif body.content_type == "form-data":
        form_data = {}
        try:
            parsed = json.loads(content)
            if isinstance(parsed, dict):
                form_data = {str(k): str(v) for k, v in parsed.items()}
        except json.JSONDecodeError:
            if "&" in content and "=" in content:
                pairs = content.split("&")
                for pair in pairs:
                    if "=" in pair:
                        key, value = pair.split("=", 1)
                        form_data[key.strip()] = value.strip()
            else:
                lines = content.strip().split("\n")
                for line in lines:
                    if "=" in line:
                        key, value = line.split("=", 1)
                        form_data[key.strip()] = value.strip()

    elif body.content_type == "raw":
        data = content

    return data, json_data, form_data, headers


def _get_status_text(status_code: int, reason: str = "") -> str:
    """Get human-readable status text for HTTP status code."""
    if reason:
        return reason
    return HTTP_STATUS_TEXT.get(status_code, "Unknown Status")


def _create_error_response(error_message: str, elapsed_ms: float = 0.0) -> ResponseModel:
    """Create a Response object for error cases."""
    return ResponseModel(
        status_code=0,
        status_text="Error",
        headers={},
        body=error_message,
        elapsed_ms=elapsed_ms,
        size_bytes=0,
        timestamp=datetime.now().isoformat(),
    )


def execute_request(
    request: RequestModel,
    variables: Dict[str, str] = None,
    timeout: float = DEFAULT_TIMEOUT
) -> ResponseModel:
    """Execute an HTTP request and return the response."""
    if variables is None:
        variables = {}

    method = request.method.upper()
    supported_methods = {"GET", "POST", "PUT", "DELETE", "PATCH", "HEAD", "OPTIONS"}

    if method not in supported_methods:
        return _create_error_response(
            f"Unsupported HTTP method: {method}. "
            f"Supported methods: {', '.join(sorted(supported_methods))}"
        )

    url = substitute_variables(request.url, variables)

    if not url:
        return _create_error_response("URL is required")

    if not url.startswith(("http://", "https://")):
        return _create_error_response(
            f"Invalid URL: {url}. URL must start with http:// or https://"
        )

    headers = _build_headers(request.headers, variables)
    params = _build_params(request.params, variables)
    data, json_data, form_data, headers = _prepare_body(request.body, headers, variables)

    start_time = time.perf_counter()

    try:
        response = requests.request(
            method=method,
            url=url,
            headers=headers,
            params=params,
            data=data if data else form_data,
            json=json_data,
            timeout=timeout,
            allow_redirects=True,
        )

        elapsed_ms = (time.perf_counter() - start_time) * 1000

        try:
            response_body = response.text
        except Exception:
            try:
                response_body = response.content.decode("utf-8", errors="replace")
            except Exception:
                response_body = "<Binary content>"

        size_bytes = len(response.content) if response.content else 0
        response_headers = dict(response.headers)

        return ResponseModel(
            status_code=response.status_code,
            status_text=_get_status_text(response.status_code, response.reason),
            headers=response_headers,
            body=response_body,
            elapsed_ms=round(elapsed_ms, 2),
            size_bytes=size_bytes,
            timestamp=datetime.now().isoformat(),
        )

    except Timeout as e:
        elapsed_ms = (time.perf_counter() - start_time) * 1000
        return _create_error_response(
            f"Request timed out after {timeout} seconds: {str(e)}",
            elapsed_ms=round(elapsed_ms, 2)
        )

    except ConnectionError as e:
        elapsed_ms = (time.perf_counter() - start_time) * 1000
        return _create_error_response(
            f"Connection error: {str(e)}",
            elapsed_ms=round(elapsed_ms, 2)
        )

    except HTTPError as e:
        elapsed_ms = (time.perf_counter() - start_time) * 1000
        return _create_error_response(
            f"HTTP error: {str(e)}",
            elapsed_ms=round(elapsed_ms, 2)
        )

    except RequestException as e:
        elapsed_ms = (time.perf_counter() - start_time) * 1000
        return _create_error_response(
            f"Request failed: {str(e)}",
            elapsed_ms=round(elapsed_ms, 2)
        )

    except Exception as e:
        elapsed_ms = (time.perf_counter() - start_time) * 1000
        return _create_error_response(
            f"Unexpected error: {type(e).__name__}: {str(e)}",
            elapsed_ms=round(elapsed_ms, 2)
        )
