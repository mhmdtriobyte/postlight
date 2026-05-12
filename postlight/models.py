"""Data models for Postlight API testing tool."""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
from datetime import datetime
import uuid


@dataclass
class Header:
    """HTTP header key-value pair."""
    key: str
    value: str
    enabled: bool = True

    def to_dict(self) -> Dict[str, Any]:
        return {"key": self.key, "value": self.value, "enabled": self.enabled}

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Header":
        return cls(
            key=data.get("key", ""),
            value=data.get("value", ""),
            enabled=data.get("enabled", True),
        )


@dataclass
class QueryParam:
    """URL query parameter."""
    key: str
    value: str
    enabled: bool = True

    def to_dict(self) -> Dict[str, Any]:
        return {"key": self.key, "value": self.value, "enabled": self.enabled}

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "QueryParam":
        return cls(
            key=data.get("key", ""),
            value=data.get("value", ""),
            enabled=data.get("enabled", True),
        )


@dataclass
class RequestBody:
    """Request body with type information."""
    content_type: str = "none"  # none, json, form-data, raw
    content: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {"content_type": self.content_type, "content": self.content}

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "RequestBody":
        return cls(
            content_type=data.get("content_type", "none"),
            content=data.get("content", ""),
        )


@dataclass
class Request:
    """API request model."""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str = "New Request"
    method: str = "GET"
    url: str = ""
    headers: List[Header] = field(default_factory=list)
    params: List[QueryParam] = field(default_factory=list)
    body: RequestBody = field(default_factory=RequestBody)
    folder_id: Optional[str] = None
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "method": self.method,
            "url": self.url,
            "headers": [h.to_dict() for h in self.headers],
            "params": [p.to_dict() for p in self.params],
            "body": self.body.to_dict(),
            "folder_id": self.folder_id,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Request":
        return cls(
            id=data.get("id", str(uuid.uuid4())),
            name=data.get("name", "New Request"),
            method=data.get("method", "GET"),
            url=data.get("url", ""),
            headers=[Header.from_dict(h) for h in data.get("headers", [])],
            params=[QueryParam.from_dict(p) for p in data.get("params", [])],
            body=RequestBody.from_dict(data.get("body", {})),
            folder_id=data.get("folder_id"),
            created_at=data.get("created_at", datetime.now().isoformat()),
            updated_at=data.get("updated_at", datetime.now().isoformat()),
        )


@dataclass
class Response:
    """API response model."""
    status_code: int
    status_text: str
    headers: Dict[str, str]
    body: str
    elapsed_ms: float
    size_bytes: int
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "status_code": self.status_code,
            "status_text": self.status_text,
            "headers": self.headers,
            "body": self.body,
            "elapsed_ms": self.elapsed_ms,
            "size_bytes": self.size_bytes,
            "timestamp": self.timestamp,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Response":
        return cls(
            status_code=data.get("status_code", 0),
            status_text=data.get("status_text", ""),
            headers=data.get("headers", {}),
            body=data.get("body", ""),
            elapsed_ms=data.get("elapsed_ms", 0.0),
            size_bytes=data.get("size_bytes", 0),
            timestamp=data.get("timestamp", datetime.now().isoformat()),
        )


@dataclass
class HistoryEntry:
    """Request history entry."""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    request: Request = field(default_factory=Request)
    response: Optional[Response] = None
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "request": self.request.to_dict(),
            "response": self.response.to_dict() if self.response else None,
            "timestamp": self.timestamp,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "HistoryEntry":
        return cls(
            id=data.get("id", str(uuid.uuid4())),
            request=Request.from_dict(data.get("request", {})),
            response=Response.from_dict(data["response"]) if data.get("response") else None,
            timestamp=data.get("timestamp", datetime.now().isoformat()),
        )


@dataclass
class Folder:
    """Collection folder."""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str = "New Folder"
    parent_id: Optional[str] = None
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "parent_id": self.parent_id,
            "created_at": self.created_at,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Folder":
        return cls(
            id=data.get("id", str(uuid.uuid4())),
            name=data.get("name", "New Folder"),
            parent_id=data.get("parent_id"),
            created_at=data.get("created_at", datetime.now().isoformat()),
        )


@dataclass
class Collection:
    """Request collection with folders and requests."""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str = "New Collection"
    folders: List[Folder] = field(default_factory=list)
    requests: List[Request] = field(default_factory=list)
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "folders": [f.to_dict() for f in self.folders],
            "requests": [r.to_dict() for r in self.requests],
            "created_at": self.created_at,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Collection":
        return cls(
            id=data.get("id", str(uuid.uuid4())),
            name=data.get("name", "New Collection"),
            folders=[Folder.from_dict(f) for f in data.get("folders", [])],
            requests=[Request.from_dict(r) for r in data.get("requests", [])],
            created_at=data.get("created_at", datetime.now().isoformat()),
        )


@dataclass
class Environment:
    """Environment with variables."""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str = "New Environment"
    variables: Dict[str, str] = field(default_factory=dict)
    is_active: bool = False
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "variables": self.variables,
            "is_active": self.is_active,
            "created_at": self.created_at,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Environment":
        return cls(
            id=data.get("id", str(uuid.uuid4())),
            name=data.get("name", "New Environment"),
            variables=data.get("variables", {}),
            is_active=data.get("is_active", False),
            created_at=data.get("created_at", datetime.now().isoformat()),
        )


HTTP_METHODS = ["GET", "POST", "PUT", "DELETE", "PATCH", "HEAD", "OPTIONS"]

METHOD_COLORS = {
    "GET": "green",
    "POST": "yellow",
    "PUT": "blue",
    "DELETE": "red",
    "PATCH": "magenta",
    "HEAD": "cyan",
    "OPTIONS": "white",
}
