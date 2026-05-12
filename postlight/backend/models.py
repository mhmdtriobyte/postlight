"""Pydantic models for API request/response validation."""

from pydantic import BaseModel, Field
from typing import Dict, List, Optional
from datetime import datetime
import uuid


class HeaderModel(BaseModel):
    key: str
    value: str
    enabled: bool = True


class QueryParamModel(BaseModel):
    key: str
    value: str
    enabled: bool = True


class RequestBodyModel(BaseModel):
    content_type: str = "none"  # none, json, form-data, raw
    content: str = ""


class RequestModel(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str = "New Request"
    method: str = "GET"
    url: str = ""
    headers: List[HeaderModel] = Field(default_factory=list)
    params: List[QueryParamModel] = Field(default_factory=list)
    body: RequestBodyModel = Field(default_factory=RequestBodyModel)
    folder_id: Optional[str] = None
    created_at: str = Field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = Field(default_factory=lambda: datetime.now().isoformat())


class ResponseModel(BaseModel):
    status_code: int
    status_text: str
    headers: Dict[str, str]
    body: str
    elapsed_ms: float
    size_bytes: int
    timestamp: str = Field(default_factory=lambda: datetime.now().isoformat())


class FolderModel(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str = "New Folder"
    parent_id: Optional[str] = None
    created_at: str = Field(default_factory=lambda: datetime.now().isoformat())


class CollectionModel(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str = "New Collection"
    folders: List[FolderModel] = Field(default_factory=list)
    requests: List[RequestModel] = Field(default_factory=list)
    created_at: str = Field(default_factory=lambda: datetime.now().isoformat())


class EnvironmentModel(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str = "New Environment"
    variables: Dict[str, str] = Field(default_factory=dict)
    is_active: bool = False
    created_at: str = Field(default_factory=lambda: datetime.now().isoformat())


class HistoryEntryModel(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    request: RequestModel
    response: Optional[ResponseModel] = None
    timestamp: str = Field(default_factory=lambda: datetime.now().isoformat())


# Request/Response schemas for API endpoints
class ExecuteRequestPayload(BaseModel):
    request: RequestModel
    variables: Dict[str, str] = Field(default_factory=dict)
    timeout: float = 30.0


class ExportRequestPayload(BaseModel):
    request: RequestModel
    variables: Dict[str, str] = Field(default_factory=dict)
    format: str = "curl"  # curl, python, javascript, nodejs


class SaveRequestPayload(BaseModel):
    collection_id: str
    request: RequestModel
