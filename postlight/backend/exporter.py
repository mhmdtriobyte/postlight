"""Code exporter for Postlight API testing tool.

This module exports RequestModel objects to various code formats including
curl, Python requests, JavaScript fetch, and Node.js axios.
"""

import json
import re
from typing import Dict, Optional
from urllib.parse import urlencode, urlparse, urlunparse, parse_qs

from .models import RequestModel


def substitute_variables(
    text: str, variables: Optional[Dict[str, str]] = None
) -> str:
    """Substitute {{variable}} placeholders with their values.

    Args:
        text: The text containing {{variable}} placeholders.
        variables: Dictionary mapping variable names to values.

    Returns:
        Text with all placeholders substituted.
    """
    if not variables or not text:
        return text

    def replace_match(match: re.Match) -> str:
        var_name = match.group(1).strip()
        return variables.get(var_name, match.group(0))

    # Match {{variable_name}} pattern, allowing whitespace inside braces
    pattern = r"\{\{\s*([^}]+?)\s*\}\}"
    return re.sub(pattern, replace_match, text)


def _build_url_with_params(
    request: RequestModel, variables: Optional[Dict[str, str]] = None
) -> str:
    """Build the complete URL with query parameters.

    Args:
        request: The RequestModel object.
        variables: Optional variables for substitution.

    Returns:
        Complete URL string with query parameters appended.
    """
    url = substitute_variables(request.url, variables)

    # Get enabled query params
    enabled_params = [
        (
            substitute_variables(p.key, variables),
            substitute_variables(p.value, variables),
        )
        for p in request.params
        if p.enabled and p.key.strip()
    ]

    if not enabled_params:
        return url

    # Parse existing URL to handle cases where URL already has params
    parsed = urlparse(url)
    existing_params = parse_qs(parsed.query, keep_blank_values=True)

    # Convert existing params to list of tuples (flattening single-item lists)
    param_list = []
    for key, values in existing_params.items():
        for value in values:
            param_list.append((key, value))

    # Add new params
    param_list.extend(enabled_params)

    # Rebuild URL with all params
    new_query = urlencode(param_list)
    new_parsed = parsed._replace(query=new_query)

    return urlunparse(new_parsed)


def _get_enabled_headers(
    request: RequestModel, variables: Optional[Dict[str, str]] = None
) -> Dict[str, str]:
    """Get dictionary of enabled headers with variables substituted.

    Args:
        request: The RequestModel object.
        variables: Optional variables for substitution.

    Returns:
        Dictionary of header key-value pairs.
    """
    headers = {}
    for header in request.headers:
        if header.enabled and header.key.strip():
            key = substitute_variables(header.key, variables)
            value = substitute_variables(header.value, variables)
            headers[key] = value
    return headers


def _escape_shell_string(text: str) -> str:
    """Escape a string for safe use in shell commands.

    Args:
        text: The string to escape.

    Returns:
        Shell-escaped string wrapped in single quotes.
    """
    # For shell, single quotes are safest but we need to handle
    # single quotes within the string
    if "'" in text:
        # Replace ' with '\'' (end quote, escaped quote, start quote)
        escaped = text.replace("'", "'\\''")
        return f"'{escaped}'"
    return f"'{text}'"


def _get_body_content(
    request: RequestModel, variables: Optional[Dict[str, str]] = None
) -> Optional[str]:
    """Get the request body content with variables substituted.

    Args:
        request: The RequestModel object.
        variables: Optional variables for substitution.

    Returns:
        Body content string or None if no body.
    """
    if request.body.content_type == "none" or not request.body.content.strip():
        return None
    return substitute_variables(request.body.content, variables)


def _is_json_content_type(headers: Dict[str, str]) -> bool:
    """Check if headers indicate JSON content type.

    Args:
        headers: Dictionary of headers.

    Returns:
        True if content-type is JSON.
    """
    content_type = headers.get("Content-Type", headers.get("content-type", ""))
    return "application/json" in content_type.lower()


def export_to_curl(
    request: RequestModel, variables: Optional[Dict[str, str]] = None
) -> str:
    """Export request to curl command.

    Args:
        request: The RequestModel object to export.
        variables: Optional dictionary of variables for substitution.

    Returns:
        curl command string ready for execution.
    """
    parts = ["curl"]

    # Add method
    method = request.method.upper()
    parts.append(f"-X {method}")

    # Get headers and body
    headers = _get_enabled_headers(request, variables)
    body = _get_body_content(request, variables)

    # Add Content-Type header for JSON body if not already present
    if body and request.body.content_type == "json":
        has_content_type = any(k.lower() == "content-type" for k in headers.keys())
        if not has_content_type:
            headers["Content-Type"] = "application/json"

    # Add headers
    for key, value in headers.items():
        escaped_value = value.replace('"', '\\"')
        parts.append(f'-H "{key}: {escaped_value}"')

    # Add body data
    if body:
        if request.body.content_type == "json" or _is_json_content_type(headers):
            # Try to compact JSON for cleaner output
            try:
                parsed_json = json.loads(body)
                compact_body = json.dumps(parsed_json, separators=(",", ":"))
                escaped_body = compact_body.replace("'", "'\\''")
                parts.append(f"-d '{escaped_body}'")
            except json.JSONDecodeError:
                # Not valid JSON, use as-is with escaping
                escaped_body = body.replace("'", "'\\''")
                parts.append(f"-d '{escaped_body}'")
        else:
            # Non-JSON body
            escaped_body = body.replace("'", "'\\''")
            parts.append(f"-d '{escaped_body}'")

    # Add URL (must be last)
    url = _build_url_with_params(request, variables)
    parts.append(f'"{url}"')

    return " \\\n  ".join(parts)


def export_to_python(
    request: RequestModel, variables: Optional[Dict[str, str]] = None
) -> str:
    """Export request to Python requests library code.

    Args:
        request: The RequestModel object to export.
        variables: Optional dictionary of variables for substitution.

    Returns:
        Python code string using requests library.
    """
    lines = []

    # Imports
    lines.append("import requests")
    lines.append("")

    # URL
    url = substitute_variables(request.url, variables)
    lines.append(f'url = "{url}"')
    lines.append("")

    # Headers
    headers = _get_enabled_headers(request, variables)
    body = _get_body_content(request, variables)

    # Add Content-Type for JSON if needed
    if body and request.body.content_type == "json":
        has_content_type = any(k.lower() == "content-type" for k in headers.keys())
        if not has_content_type:
            headers["Content-Type"] = "application/json"

    if headers:
        lines.append("headers = {")
        for key, value in headers.items():
            escaped_value = value.replace('"', '\\"')
            lines.append(f'    "{key}": "{escaped_value}",')
        lines.append("}")
        lines.append("")

    # Query params
    enabled_params = [
        (
            substitute_variables(p.key, variables),
            substitute_variables(p.value, variables),
        )
        for p in request.params
        if p.enabled and p.key.strip()
    ]

    if enabled_params:
        lines.append("params = {")
        for key, value in enabled_params:
            escaped_key = key.replace('"', '\\"')
            escaped_value = value.replace('"', '\\"')
            lines.append(f'    "{escaped_key}": "{escaped_value}",')
        lines.append("}")
        lines.append("")

    # Body
    json_body = None
    data_body = None

    if body:
        if request.body.content_type == "json":
            try:
                # Parse and re-format JSON for clean Python dict
                parsed_json = json.loads(body)
                json_body = parsed_json
                lines.append(f"json_data = {json.dumps(parsed_json, indent=4)}")
                lines.append("")
            except json.JSONDecodeError:
                # Not valid JSON, use as string data
                data_body = body
                escaped_body = body.replace('"', '\\"').replace("\n", "\\n")
                lines.append(f'data = "{escaped_body}"')
                lines.append("")
        else:
            data_body = body
            # Handle multiline body
            if "\n" in body:
                lines.append('data = """')
                lines.append(body)
                lines.append('"""')
            else:
                escaped_body = body.replace('"', '\\"')
                lines.append(f'data = "{escaped_body}"')
            lines.append("")

    # Build request call
    method = request.method.lower()

    # Build kwargs
    kwargs = []
    if headers:
        kwargs.append("headers=headers")
    if enabled_params:
        kwargs.append("params=params")
    if json_body is not None:
        kwargs.append("json=json_data")
    elif data_body is not None:
        kwargs.append("data=data")

    kwargs_str = ", ".join(kwargs)
    if kwargs_str:
        kwargs_str = ", " + kwargs_str

    lines.append(f"response = requests.{method}(url{kwargs_str})")
    lines.append("")
    lines.append("# Print response")
    lines.append('print(f"Status: {response.status_code}")')
    lines.append('print(f"Headers: {dict(response.headers)}")')
    lines.append('print(f"Body: {response.text}")')

    return "\n".join(lines)


def export_to_javascript(
    request: RequestModel, variables: Optional[Dict[str, str]] = None
) -> str:
    """Export request to JavaScript fetch API code.

    Args:
        request: The RequestModel object to export.
        variables: Optional dictionary of variables for substitution.

    Returns:
        JavaScript code string using fetch API.
    """
    lines = []

    # URL with params
    url = _build_url_with_params(request, variables)
    lines.append(f'const url = "{url}";')
    lines.append("")

    # Build options object
    lines.append("const options = {")
    lines.append(f'  method: "{request.method.upper()}",')

    # Headers
    headers = _get_enabled_headers(request, variables)
    body = _get_body_content(request, variables)

    # Add Content-Type for JSON if needed
    if body and request.body.content_type == "json":
        has_content_type = any(k.lower() == "content-type" for k in headers.keys())
        if not has_content_type:
            headers["Content-Type"] = "application/json"

    if headers:
        lines.append("  headers: {")
        header_items = list(headers.items())
        for i, (key, value) in enumerate(header_items):
            escaped_value = value.replace('"', '\\"')
            comma = "," if i < len(header_items) - 1 else ""
            lines.append(f'    "{key}": "{escaped_value}"{comma}')
        lines.append("  },")

    # Body
    if body:
        if request.body.content_type == "json":
            try:
                # Parse and format as JS object
                parsed_json = json.loads(body)
                json_str = json.dumps(parsed_json, indent=4)
                # Convert to JavaScript style
                lines.append(f"  body: JSON.stringify({json_str})")
            except json.JSONDecodeError:
                escaped_body = (
                    body.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")
                )
                lines.append(f'  body: "{escaped_body}"')
        else:
            escaped_body = (
                body.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")
            )
            lines.append(f'  body: "{escaped_body}"')

    lines.append("};")
    lines.append("")

    # Fetch call
    lines.append("fetch(url, options)")
    lines.append("  .then(response => {")
    lines.append("    console.log('Status:', response.status);")
    lines.append("    return response.json();")
    lines.append("  })")
    lines.append("  .then(data => {")
    lines.append("    console.log('Response:', data);")
    lines.append("  })")
    lines.append("  .catch(error => {")
    lines.append("    console.error('Error:', error);")
    lines.append("  });")

    return "\n".join(lines)


def export_to_nodejs(
    request: RequestModel, variables: Optional[Dict[str, str]] = None
) -> str:
    """Export request to Node.js axios code.

    Args:
        request: The RequestModel object to export.
        variables: Optional dictionary of variables for substitution.

    Returns:
        Node.js code string using axios library.
    """
    lines = []

    # Require statement
    lines.append("const axios = require('axios');")
    lines.append("")

    # Build config object
    lines.append("const config = {")
    lines.append(f'  method: "{request.method.lower()}",')

    # URL
    url = substitute_variables(request.url, variables)
    lines.append(f'  url: "{url}",')

    # Headers
    headers = _get_enabled_headers(request, variables)
    body = _get_body_content(request, variables)

    # Add Content-Type for JSON if needed
    if body and request.body.content_type == "json":
        has_content_type = any(k.lower() == "content-type" for k in headers.keys())
        if not has_content_type:
            headers["Content-Type"] = "application/json"

    if headers:
        lines.append("  headers: {")
        header_items = list(headers.items())
        for i, (key, value) in enumerate(header_items):
            escaped_value = value.replace("'", "\\'")
            comma = "," if i < len(header_items) - 1 else ""
            lines.append(f"    '{key}': '{escaped_value}'{comma}")
        lines.append("  },")

    # Query params
    enabled_params = [
        (
            substitute_variables(p.key, variables),
            substitute_variables(p.value, variables),
        )
        for p in request.params
        if p.enabled and p.key.strip()
    ]

    if enabled_params:
        lines.append("  params: {")
        for i, (key, value) in enumerate(enabled_params):
            escaped_key = key.replace("'", "\\'")
            escaped_value = value.replace("'", "\\'")
            comma = "," if i < len(enabled_params) - 1 else ""
            lines.append(f"    '{escaped_key}': '{escaped_value}'{comma}")
        lines.append("  },")

    # Body/Data
    if body:
        if request.body.content_type == "json":
            try:
                parsed_json = json.loads(body)
                # Format JSON with proper indentation
                json_str = json.dumps(parsed_json, indent=4)
                # Indent each line for proper formatting in config object
                json_lines = json_str.split("\n")
                lines.append(f"  data: {json_lines[0]}")
                for json_line in json_lines[1:]:
                    lines.append(f"  {json_line}")
                # Add trailing comma if last line ends with }
                if lines[-1].endswith("}"):
                    lines[-1] = lines[-1] + ","
            except json.JSONDecodeError:
                escaped_body = body.replace("'", "\\'").replace("\n", "\\n")
                lines.append(f"  data: '{escaped_body}',")
        else:
            escaped_body = body.replace("'", "\\'").replace("\n", "\\n")
            lines.append(f"  data: '{escaped_body}',")

    lines.append("};")
    lines.append("")

    # Axios call
    lines.append("axios(config)")
    lines.append("  .then(response => {")
    lines.append("    console.log('Status:', response.status);")
    lines.append("    console.log('Headers:', response.headers);")
    lines.append("    console.log('Data:', response.data);")
    lines.append("  })")
    lines.append("  .catch(error => {")
    lines.append("    console.error('Error:', error.message);")
    lines.append("    if (error.response) {")
    lines.append("      console.error('Response:', error.response.data);")
    lines.append("    }")
    lines.append("  });")

    return "\n".join(lines)


def export_request(
    request: RequestModel,
    format: str,
    variables: Optional[Dict[str, str]] = None,
) -> str:
    """Export request to specified format.

    Args:
        request: The RequestModel object to export.
        format: Export format - one of 'curl', 'python', 'javascript', 'nodejs'.
        variables: Optional dictionary of variables for substitution.

    Returns:
        Code string in the specified format.

    Raises:
        ValueError: If format is not supported.
    """
    exporters = {
        "curl": export_to_curl,
        "python": export_to_python,
        "javascript": export_to_javascript,
        "nodejs": export_to_nodejs,
    }

    if format not in exporters:
        supported = ", ".join(exporters.keys())
        raise ValueError(f"Unsupported format: {format}. Supported formats: {supported}")

    return exporters[format](request, variables)
