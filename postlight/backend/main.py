"""FastAPI application for Postlight API testing tool.

This module provides the REST API endpoints for the Postlight API tester,
including request execution, code export, and CRUD operations for
collections, environments, and history.
"""

import logging
from typing import Dict, List, Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from .models import (
    CollectionModel,
    EnvironmentModel,
    ExecuteRequestPayload,
    ExportRequestPayload,
    HistoryEntryModel,
    RequestModel,
    ResponseModel,
    SaveRequestPayload,
)
from .request_handler import execute_request
from .exporter import export_request
from . import storage

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# Create FastAPI application
app = FastAPI(
    title="Postlight API Tester",
    description="Backend API for Postlight - a modern API testing tool",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
)

# Configure CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# -----------------------------------------------------------------------------
# Response Models
# -----------------------------------------------------------------------------


class SuccessResponse(BaseModel):
    """Generic success response."""

    success: bool = True
    message: str = "Operation completed successfully"


class ErrorResponse(BaseModel):
    """Generic error response."""

    success: bool = False
    error: str


class ExecuteResponse(BaseModel):
    """Response from request execution."""

    success: bool = True
    response: ResponseModel


class ExportResponse(BaseModel):
    """Response from code export."""

    success: bool = True
    code: str
    format: str


class CollectionListResponse(BaseModel):
    """Response containing list of collections."""

    success: bool = True
    collections: List[CollectionModel]


class CollectionResponse(BaseModel):
    """Response containing a single collection."""

    success: bool = True
    collection: CollectionModel


class EnvironmentListResponse(BaseModel):
    """Response containing list of environments."""

    success: bool = True
    environments: List[EnvironmentModel]


class EnvironmentResponse(BaseModel):
    """Response containing a single environment."""

    success: bool = True
    environment: EnvironmentModel


class HistoryListResponse(BaseModel):
    """Response containing request history."""

    success: bool = True
    history: List[HistoryEntryModel]


class StorageStatsResponse(BaseModel):
    """Response containing storage statistics."""

    success: bool = True
    stats: Dict


# -----------------------------------------------------------------------------
# Health Check Endpoint
# -----------------------------------------------------------------------------


@app.get("/api/health", tags=["Health"])
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "postlight-api"}


@app.get("/api/stats", response_model=StorageStatsResponse, tags=["Health"])
async def get_storage_stats():
    """Get storage statistics."""
    try:
        stats = storage.get_storage_stats()
        return StorageStatsResponse(stats=stats)
    except Exception as e:
        logger.error(f"Failed to get storage stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# -----------------------------------------------------------------------------
# Request Execution Endpoints
# -----------------------------------------------------------------------------


@app.post("/api/execute", response_model=ExecuteResponse, tags=["Requests"])
async def execute_http_request(payload: ExecuteRequestPayload):
    """Execute an HTTP request.

    Takes a request configuration and optional variables, executes the HTTP
    request, and returns the response. Also saves the request to history.

    Args:
        payload: ExecuteRequestPayload containing request, variables, and timeout

    Returns:
        ExecuteResponse with the HTTP response details
    """
    try:
        logger.info(
            f"Executing {payload.request.method} request to {payload.request.url}"
        )

        # Execute the request
        response = execute_request(
            request=payload.request,
            variables=payload.variables,
            timeout=payload.timeout,
        )

        # Save to history
        history_entry = HistoryEntryModel(
            request=payload.request,
            response=response,
        )
        storage.add_to_history(history_entry)

        return ExecuteResponse(response=response)

    except Exception as e:
        logger.error(f"Request execution failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# -----------------------------------------------------------------------------
# Code Export Endpoints
# -----------------------------------------------------------------------------


@app.post("/api/export", response_model=ExportResponse, tags=["Export"])
async def export_to_code(payload: ExportRequestPayload):
    """Export request to code in specified format.

    Args:
        payload: ExportRequestPayload containing request, variables, and format

    Returns:
        ExportResponse with the generated code
    """
    try:
        logger.info(f"Exporting request to {payload.format}")

        code = export_request(
            request=payload.request,
            format=payload.format,
            variables=payload.variables,
        )

        return ExportResponse(code=code, format=payload.format)

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Export failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# -----------------------------------------------------------------------------
# Collections CRUD Endpoints
# -----------------------------------------------------------------------------


@app.get(
    "/api/collections", response_model=CollectionListResponse, tags=["Collections"]
)
async def get_collections():
    """Get all collections."""
    try:
        collections = storage.load_collections()
        return CollectionListResponse(collections=collections)
    except Exception as e:
        logger.error(f"Failed to load collections: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get(
    "/api/collections/{collection_id}",
    response_model=CollectionResponse,
    tags=["Collections"],
)
async def get_collection(collection_id: str):
    """Get a specific collection by ID."""
    collection = storage.get_collection_by_id(collection_id)
    if collection is None:
        raise HTTPException(status_code=404, detail="Collection not found")
    return CollectionResponse(collection=collection)


@app.post(
    "/api/collections", response_model=CollectionResponse, tags=["Collections"]
)
async def create_collection(collection: CollectionModel):
    """Create a new collection."""
    try:
        if storage.create_collection(collection):
            return CollectionResponse(collection=collection)
        raise HTTPException(status_code=500, detail="Failed to create collection")
    except Exception as e:
        logger.error(f"Failed to create collection: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.put(
    "/api/collections/{collection_id}",
    response_model=CollectionResponse,
    tags=["Collections"],
)
async def update_collection(collection_id: str, collection: CollectionModel):
    """Update an existing collection."""
    # Ensure the ID matches
    if collection.id != collection_id:
        collection.id = collection_id

    if not storage.update_collection(collection):
        raise HTTPException(status_code=404, detail="Collection not found")

    return CollectionResponse(collection=collection)


@app.delete(
    "/api/collections/{collection_id}",
    response_model=SuccessResponse,
    tags=["Collections"],
)
async def delete_collection(collection_id: str):
    """Delete a collection."""
    if not storage.delete_collection(collection_id):
        raise HTTPException(status_code=404, detail="Collection not found")
    return SuccessResponse(message="Collection deleted successfully")


@app.post(
    "/api/collections/{collection_id}/requests",
    response_model=CollectionResponse,
    tags=["Collections"],
)
async def add_request_to_collection(collection_id: str, request: RequestModel):
    """Add a request to a collection."""
    collection = storage.add_request_to_collection(collection_id, request)
    if collection is None:
        raise HTTPException(status_code=404, detail="Collection not found")
    return CollectionResponse(collection=collection)


@app.delete(
    "/api/collections/{collection_id}/requests/{request_id}",
    response_model=CollectionResponse,
    tags=["Collections"],
)
async def remove_request_from_collection(collection_id: str, request_id: str):
    """Remove a request from a collection."""
    collection = storage.remove_request_from_collection(collection_id, request_id)
    if collection is None:
        raise HTTPException(status_code=404, detail="Collection or request not found")
    return CollectionResponse(collection=collection)


# -----------------------------------------------------------------------------
# Environments CRUD Endpoints
# -----------------------------------------------------------------------------


@app.get(
    "/api/environments", response_model=EnvironmentListResponse, tags=["Environments"]
)
async def get_environments():
    """Get all environments."""
    try:
        environments = storage.load_environments()
        return EnvironmentListResponse(environments=environments)
    except Exception as e:
        logger.error(f"Failed to load environments: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get(
    "/api/environments/active",
    response_model=EnvironmentResponse,
    tags=["Environments"],
)
async def get_active_environment():
    """Get the currently active environment."""
    environment = storage.get_active_environment()
    if environment is None:
        raise HTTPException(status_code=404, detail="No active environment")
    return EnvironmentResponse(environment=environment)


@app.get(
    "/api/environments/{environment_id}",
    response_model=EnvironmentResponse,
    tags=["Environments"],
)
async def get_environment(environment_id: str):
    """Get a specific environment by ID."""
    environment = storage.get_environment_by_id(environment_id)
    if environment is None:
        raise HTTPException(status_code=404, detail="Environment not found")
    return EnvironmentResponse(environment=environment)


@app.post(
    "/api/environments", response_model=EnvironmentResponse, tags=["Environments"]
)
async def create_environment(environment: EnvironmentModel):
    """Create a new environment."""
    try:
        if storage.create_environment(environment):
            return EnvironmentResponse(environment=environment)
        raise HTTPException(status_code=500, detail="Failed to create environment")
    except Exception as e:
        logger.error(f"Failed to create environment: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.put(
    "/api/environments/{environment_id}",
    response_model=EnvironmentResponse,
    tags=["Environments"],
)
async def update_environment(environment_id: str, environment: EnvironmentModel):
    """Update an existing environment."""
    # Ensure the ID matches
    if environment.id != environment_id:
        environment.id = environment_id

    if not storage.update_environment(environment):
        raise HTTPException(status_code=404, detail="Environment not found")

    return EnvironmentResponse(environment=environment)


@app.delete(
    "/api/environments/{environment_id}",
    response_model=SuccessResponse,
    tags=["Environments"],
)
async def delete_environment(environment_id: str):
    """Delete an environment."""
    if not storage.delete_environment(environment_id):
        raise HTTPException(status_code=404, detail="Environment not found")
    return SuccessResponse(message="Environment deleted successfully")


@app.post(
    "/api/environments/{environment_id}/activate",
    response_model=SuccessResponse,
    tags=["Environments"],
)
async def activate_environment(environment_id: str):
    """Set an environment as active."""
    # First check if environment exists
    if storage.get_environment_by_id(environment_id) is None:
        raise HTTPException(status_code=404, detail="Environment not found")

    if not storage.set_active_environment(environment_id):
        raise HTTPException(status_code=500, detail="Failed to activate environment")

    return SuccessResponse(message="Environment activated successfully")


@app.post(
    "/api/environments/deactivate",
    response_model=SuccessResponse,
    tags=["Environments"],
)
async def deactivate_all_environments():
    """Deactivate all environments."""
    if not storage.set_active_environment(None):
        raise HTTPException(
            status_code=500, detail="Failed to deactivate environments"
        )
    return SuccessResponse(message="All environments deactivated")


# -----------------------------------------------------------------------------
# History Endpoints
# -----------------------------------------------------------------------------


@app.get("/api/history", response_model=HistoryListResponse, tags=["History"])
async def get_history(
    limit: Optional[int] = Query(None, ge=1, le=100, description="Limit results"),
    offset: Optional[int] = Query(None, ge=0, description="Offset for pagination"),
):
    """Get request history.

    Args:
        limit: Optional limit on number of entries returned
        offset: Optional offset for pagination

    Returns:
        HistoryListResponse with list of history entries
    """
    try:
        history = storage.load_history()

        # Apply pagination
        if offset is not None:
            history = history[offset:]
        if limit is not None:
            history = history[:limit]

        return HistoryListResponse(history=history)
    except Exception as e:
        logger.error(f"Failed to load history: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/history", response_model=SuccessResponse, tags=["History"])
async def clear_history():
    """Clear all request history."""
    if not storage.clear_history():
        raise HTTPException(status_code=500, detail="Failed to clear history")
    return SuccessResponse(message="History cleared successfully")


@app.post("/api/history", response_model=SuccessResponse, tags=["History"])
async def add_history_entry(entry: HistoryEntryModel):
    """Add a new entry to history."""
    if not storage.add_to_history(entry):
        raise HTTPException(status_code=500, detail="Failed to add history entry")
    return SuccessResponse(message="History entry added successfully")


# -----------------------------------------------------------------------------
# Request Save Endpoint
# -----------------------------------------------------------------------------


@app.post(
    "/api/save-request", response_model=CollectionResponse, tags=["Requests"]
)
async def save_request(payload: SaveRequestPayload):
    """Save a request to a collection.

    Args:
        payload: SaveRequestPayload containing collection_id and request

    Returns:
        CollectionResponse with the updated collection
    """
    collection = storage.add_request_to_collection(
        payload.collection_id, payload.request
    )
    if collection is None:
        raise HTTPException(status_code=404, detail="Collection not found")
    return CollectionResponse(collection=collection)


# -----------------------------------------------------------------------------
# Application Entry Point
# -----------------------------------------------------------------------------


def create_app() -> FastAPI:
    """Create and configure the FastAPI application.

    Returns:
        Configured FastAPI application instance
    """
    return app


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "postlight.backend.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info",
    )
