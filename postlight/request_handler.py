"""HTTP request handler for Postlight API testing tool.

This module provides functionality to execute HTTP requests with variable
substitution, supporting all common HTTP methods and body content types.
"""

import json
import re
import time
from datetime import datetime
from typing import Dict, Optional
from urllib.parse import urlencode

import requests
from requests.exceptions import (
    ConnectionError,
    HTTPError,
    RequestException,
    Timeout,
)

from postlight.models import Request, Response, Header, QueryParam, RequestBody


# Regex pattern for variable substitution: matches {{variableName}}
VARIABLE_PATTERN = re.compile(r"\{\{(\w+)\}\}")

# Supported HTTP methods
SUPPORTED_METHODS = frozenset({"GET", "POST", "PUT", "DELETE", "PATCH", "HEAD", "OPTIONS"})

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
    """Replace {{variable}} patterns in text with values from variables dict.

    Args:
        text: The text containing variable placeholders in {{variableName}} format.
        variables: Dictionary mapping variable names to their values.

    Returns:
        Text with all recognized variables substituted. Unrecognized variables
        are left unchanged.

    Examples:
        >>> substitute_variables("Hello {{name}}", {"name": "World"})
        'Hello World'
        >>> substitute_variables("{{base}}/api/{{version}}", {"base": "http://localhost", "version": "v1"})
        'http://localhost/api/v1'
    """
    if not text or not variables:
        return text

    def replace_match(match: re.Match) -> str:
        """Replace a single variable match with its value."""
        variable_name = match.group(1)
        return variables.get(variable_name, match.group(0))

    return VARIABLE_PATTERN.sub(replace_match, text)


def _build_headers(
    headers: list[Header],
    variables: Dict[str, str]
) -> Dict[str, str]:
    """Build headers dictionary from Header objects.

    Args:
        headers: List of Header objects.
        variables: Variables for substitution.

    Returns:
        Dictionary of header key-value pairs (only enabled headers).
    """
    result = {}
    for header in headers:
        if header.enabled and header.key:
            key = substitute_variables(header.key, variables)
            value = substitute_variables(header.value, variables)
            result[key] = value
    return result


def _build_params(
    params: list[QueryParam],
    variables: Dict[str, str]
) -> Dict[str, str]:
    """Build query parameters dictionary from QueryParam objects.

    Args:
        params: List of QueryParam objects.
        variables: Variables for substitution.

    Returns:
        Dictionary of parameter key-value pairs (only enabled params).
    """
    result = {}
    for param in params:
        if param.enabled and param.key:
            key = substitute_variables(param.key, variables)
            value = substitute_variables(param.value, variables)
            result[key] = value
    return result


def _prepare_body(
    body: RequestBody,
    headers: Dict[str, str],
    variables: Dict[str, str]
) -> tuple[Optional[str], Optional[dict], Optional[dict], Dict[str, str]]:
    """Prepare request body based on content type.

    Args:
        body: RequestBody object containing content type and content.
        headers: Current headers dictionary (may be modified).
        variables: Variables for substitution.

    Returns:
        Tuple of (data, json_data, files, updated_headers) where:
        - data: Raw string data for 'raw' content type
        - json_data: Parsed JSON for 'json' content type
        - files: Form data dict for 'form-data' content type
        - updated_headers: Headers with content-type added if needed
    """
    data = None
    json_data = None
    form_data = None

    if body.content_type == "none" or not body.content:
        return None, None, None, headers

    content = substitute_variables(body.content, variables)

    if body.content_type == "json":
        # Parse JSON content and let requests handle serialization
        try:
            json_data = json.loads(content)
        except json.JSONDecodeError:
            # If JSON parsing fails, send as raw string with JSON content-type
            data = content
            if "Content-Type" not in headers:
                headers["Content-Type"] = "application/json"

    elif body.content_type == "form-data":
        # Parse form data (key=value pairs, one per line or URL-encoded)
        form_data = {}
        try:
            # Try parsing as JSON object first (common format)
            parsed = json.loads(content)
            if isinstance(parsed, dict):
                form_data = {str(k): str(v) for k, v in parsed.items()}
        except json.JSONDecodeError:
            # Parse as key=value pairs separated by newlines or &
            if "&" in content and "=" in content:
                # URL-encoded format
                pairs = content.split("&")
                for pair in pairs:
                    if "=" in pair:
                        key, value = pair.split("=", 1)
                        form_data[key.strip()] = value.strip()
            else:
                # Newline-separated format
                lines = content.strip().split("\n")
                for line in lines:
                    if "=" in line:
                        key, value = line.split("=", 1)
                        form_data[key.strip()] = value.strip()

    elif body.content_type == "raw":
        data = content

    return data, json_data, form_data, headers


def _get_status_text(status_code: int, reason: str = "") -> str:
    """Get human-readable status text for HTTP status code.

    Args:
        status_code: HTTP status code.
        reason: Reason phrase from response (optional).

    Returns:
        Human-readable status text.
    """
    if reason:
        return reason
    return HTTP_STATUS_TEXT.get(status_code, "Unknown Status")


def _create_error_response(
    error_message: str,
    elapsed_ms: float = 0.0
) -> Response:
    """Create a Response object for error cases.

    Args:
        error_message: Description of the error.
        elapsed_ms: Time elapsed before error in milliseconds.

    Returns:
        Response object with error information.
    """
    return Response(
        status_code=0,
        status_text="Error",
        headers={},
        body=error_message,
        elapsed_ms=elapsed_ms,
        size_bytes=0,
        timestamp=datetime.now().isoformat(),
    )


def execute_request(
    request: Request,
    variables: Dict[str, str] = None,
    timeout: float = DEFAULT_TIMEOUT
) -> Response:
    """Execute an HTTP request and return the response.

    This function handles the complete lifecycle of an HTTP request including:
    - Variable substitution in URL, headers, and body
    - Building headers and query parameters from enabled items
    - Handling different body content types (json, form-data, raw, none)
    - Measuring response time
    - Capturing response data
    - Graceful error handling

    Args:
        request: Request object containing all request configuration.
        variables: Dictionary of variables for substitution. Defaults to empty dict.
        timeout: Request timeout in seconds. Defaults to 30.

    Returns:
        Response object containing status, headers, body, timing, and size info.
        On error, returns Response with status_code=0 and error message in body.

    Examples:
        >>> req = Request(method="GET", url="https://api.example.com/users")
        >>> response = execute_request(req)
        >>> print(response.status_code)
        200

        >>> req = Request(method="POST", url="{{base_url}}/users")
        >>> response = execute_request(req, {"base_url": "https://api.example.com"})
    """
    if variables is None:
        variables = {}

    # Validate HTTP method
    method = request.method.upper()
    if method not in SUPPORTED_METHODS:
        return _create_error_response(
            f"Unsupported HTTP method: {method}. "
            f"Supported methods: {', '.join(sorted(SUPPORTED_METHODS))}"
        )

    # Substitute variables in URL
    url = substitute_variables(request.url, variables)

    # Validate URL
    if not url:
        return _create_error_response("URL is required")

    if not url.startswith(("http://", "https://")):
        return _create_error_response(
            f"Invalid URL: {url}. URL must start with http:// or https://"
        )

    # Build headers from enabled Header objects
    headers = _build_headers(request.headers, variables)

    # Build query parameters from enabled QueryParam objects
    params = _build_params(request.params, variables)

    # Prepare body based on content type
    data, json_data, form_data, headers = _prepare_body(
        request.body, headers, variables
    )

    # Record start time
    start_time = time.perf_counter()

    try:
        # Execute the HTTP request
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

        # Calculate elapsed time in milliseconds
        elapsed_ms = (time.perf_counter() - start_time) * 1000

        # Extract response body
        try:
            response_body = response.text
        except Exception:
            # If text decoding fails, try to get raw content
            try:
                response_body = response.content.decode("utf-8", errors="replace")
            except Exception:
                response_body = "<Binary content>"

        # Calculate response size
        size_bytes = len(response.content) if response.content else 0

        # Convert response headers to dict
        response_headers = dict(response.headers)

        return Response(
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
