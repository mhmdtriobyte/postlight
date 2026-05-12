"""JSON storage layer for Postlight API testing tool.

This module handles JSON persistence for collections, environments, and request history.
All data is stored in the ~/.postlight/ directory.
"""

import json
import logging
from pathlib import Path
from typing import List, Optional, Tuple

from .models import (
    CollectionModel,
    EnvironmentModel,
    HistoryEntryModel,
    RequestModel,
)

# Configure module logger
logger = logging.getLogger(__name__)

# Storage configuration
STORAGE_DIR_NAME = ".postlight"
COLLECTIONS_FILE = "collections.json"
ENVIRONMENTS_FILE = "environments.json"
HISTORY_FILE = "history.json"
MAX_HISTORY_ENTRIES = 50


def get_storage_dir() -> Path:
    """Get or create the ~/.postlight storage directory.

    Returns:
        Path to the storage directory (~/.postlight)

    Raises:
        OSError: If directory creation fails due to permissions or disk issues
    """
    storage_dir = Path.home() / STORAGE_DIR_NAME

    if not storage_dir.exists():
        try:
            storage_dir.mkdir(parents=True, exist_ok=True)
            logger.info(f"Created storage directory: {storage_dir}")
        except OSError as e:
            logger.error(f"Failed to create storage directory: {e}")
            raise

    return storage_dir


def _read_json_file(file_path: Path) -> Optional[List]:
    """Read and parse a JSON file.

    Args:
        file_path: Path to the JSON file to read

    Returns:
        Parsed JSON data as a list, or None if file doesn't exist or is invalid
    """
    if not file_path.exists():
        logger.debug(f"File not found, returning empty list: {file_path}")
        return None

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            if not isinstance(data, list):
                logger.warning(
                    f"Expected list in {file_path}, got {type(data).__name__}"
                )
                return None
            return data
    except json.JSONDecodeError as e:
        logger.error(f"Invalid JSON in {file_path}: {e}")
        return None
    except OSError as e:
        logger.error(f"Failed to read {file_path}: {e}")
        return None


def _write_json_file(file_path: Path, data: List) -> bool:
    """Write data to a JSON file with pretty formatting.

    Args:
        file_path: Path to the JSON file to write
        data: List of dictionaries to serialize

    Returns:
        True if write succeeded, False otherwise
    """
    try:
        # Ensure parent directory exists
        file_path.parent.mkdir(parents=True, exist_ok=True)

        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        logger.debug(f"Successfully wrote {len(data)} items to {file_path}")
        return True
    except (OSError, TypeError) as e:
        logger.error(f"Failed to write {file_path}: {e}")
        return False


# -----------------------------------------------------------------------------
# Collections CRUD Operations
# -----------------------------------------------------------------------------


def load_collections() -> List[CollectionModel]:
    """Load all saved request collections from storage.

    Returns:
        List of CollectionModel objects. Returns empty list if file doesn't
        exist or contains invalid data.
    """
    storage_dir = get_storage_dir()
    file_path = storage_dir / COLLECTIONS_FILE

    data = _read_json_file(file_path)
    if data is None:
        return []

    collections = []
    for item in data:
        try:
            collection = CollectionModel(**item)
            collections.append(collection)
        except (KeyError, TypeError, ValueError) as e:
            logger.warning(f"Skipping invalid collection entry: {e}")
            continue

    logger.info(f"Loaded {len(collections)} collections from storage")
    return collections


def save_collections(collections: List[CollectionModel]) -> bool:
    """Save collections to JSON storage.

    Args:
        collections: List of CollectionModel objects to save

    Returns:
        True if save succeeded, False otherwise
    """
    storage_dir = get_storage_dir()
    file_path = storage_dir / COLLECTIONS_FILE

    data = [c.model_dump() for c in collections]
    success = _write_json_file(file_path, data)

    if success:
        logger.info(f"Saved {len(collections)} collections to storage")

    return success


def get_collection_by_id(collection_id: str) -> Optional[CollectionModel]:
    """Find a collection by its ID.

    Args:
        collection_id: The unique identifier of the collection

    Returns:
        The CollectionModel if found, None otherwise
    """
    collections = load_collections()
    for collection in collections:
        if collection.id == collection_id:
            return collection
    return None


def create_collection(collection: CollectionModel) -> bool:
    """Create a new collection.

    Args:
        collection: The CollectionModel to create

    Returns:
        True if creation succeeded, False otherwise
    """
    collections = load_collections()
    collections.append(collection)
    return save_collections(collections)


def update_collection(collection: CollectionModel) -> bool:
    """Update an existing collection.

    Args:
        collection: The CollectionModel with updated data

    Returns:
        True if update succeeded, False if collection not found or save failed
    """
    collections = load_collections()
    for i, c in enumerate(collections):
        if c.id == collection.id:
            collections[i] = collection
            return save_collections(collections)
    return False


def delete_collection(collection_id: str) -> bool:
    """Delete a collection by ID.

    Args:
        collection_id: The ID of the collection to delete

    Returns:
        True if deletion succeeded, False if collection not found or save failed
    """
    collections = load_collections()
    original_count = len(collections)
    collections = [c for c in collections if c.id != collection_id]

    if len(collections) == original_count:
        return False

    return save_collections(collections)


# -----------------------------------------------------------------------------
# Environments CRUD Operations
# -----------------------------------------------------------------------------


def load_environments() -> List[EnvironmentModel]:
    """Load all saved environments from storage.

    Returns:
        List of EnvironmentModel objects. Returns empty list if file doesn't
        exist or contains invalid data.
    """
    storage_dir = get_storage_dir()
    file_path = storage_dir / ENVIRONMENTS_FILE

    data = _read_json_file(file_path)
    if data is None:
        return []

    environments = []
    for item in data:
        try:
            environment = EnvironmentModel(**item)
            environments.append(environment)
        except (KeyError, TypeError, ValueError) as e:
            logger.warning(f"Skipping invalid environment entry: {e}")
            continue

    logger.info(f"Loaded {len(environments)} environments from storage")
    return environments


def save_environments(environments: List[EnvironmentModel]) -> bool:
    """Save environments to JSON storage.

    Args:
        environments: List of EnvironmentModel objects to save

    Returns:
        True if save succeeded, False otherwise
    """
    storage_dir = get_storage_dir()
    file_path = storage_dir / ENVIRONMENTS_FILE

    data = [e.model_dump() for e in environments]
    success = _write_json_file(file_path, data)

    if success:
        logger.info(f"Saved {len(environments)} environments to storage")

    return success


def get_environment_by_id(environment_id: str) -> Optional[EnvironmentModel]:
    """Find an environment by its ID.

    Args:
        environment_id: The unique identifier of the environment

    Returns:
        The EnvironmentModel if found, None otherwise
    """
    environments = load_environments()
    for environment in environments:
        if environment.id == environment_id:
            return environment
    return None


def create_environment(environment: EnvironmentModel) -> bool:
    """Create a new environment.

    Args:
        environment: The EnvironmentModel to create

    Returns:
        True if creation succeeded, False otherwise
    """
    environments = load_environments()
    environments.append(environment)
    return save_environments(environments)


def update_environment(environment: EnvironmentModel) -> bool:
    """Update an existing environment.

    Args:
        environment: The EnvironmentModel with updated data

    Returns:
        True if update succeeded, False if environment not found or save failed
    """
    environments = load_environments()
    for i, e in enumerate(environments):
        if e.id == environment.id:
            environments[i] = environment
            return save_environments(environments)
    return False


def delete_environment(environment_id: str) -> bool:
    """Delete an environment by ID.

    Args:
        environment_id: The ID of the environment to delete

    Returns:
        True if deletion succeeded, False if environment not found or save failed
    """
    environments = load_environments()
    original_count = len(environments)
    environments = [e for e in environments if e.id != environment_id]

    if len(environments) == original_count:
        return False

    return save_environments(environments)


def get_active_environment() -> Optional[EnvironmentModel]:
    """Get the currently active environment.

    Returns:
        The active EnvironmentModel if one exists, None otherwise
    """
    environments = load_environments()
    for environment in environments:
        if environment.is_active:
            return environment
    return None


def set_active_environment(environment_id: Optional[str]) -> bool:
    """Set the active environment by ID.

    Deactivates any currently active environment and activates the specified one.
    Pass None to deactivate all environments.

    Args:
        environment_id: The ID of the environment to activate, or None to
                       deactivate all

    Returns:
        True if save succeeded, False otherwise
    """
    environments = load_environments()

    for env in environments:
        env.is_active = env.id == environment_id

    return save_environments(environments)


# -----------------------------------------------------------------------------
# History Operations
# -----------------------------------------------------------------------------


def load_history() -> List[HistoryEntryModel]:
    """Load request history from storage.

    Returns:
        List of HistoryEntryModel objects, most recent first. Returns empty
        list if file doesn't exist or contains invalid data.
    """
    storage_dir = get_storage_dir()
    file_path = storage_dir / HISTORY_FILE

    data = _read_json_file(file_path)
    if data is None:
        return []

    history = []
    for item in data:
        try:
            entry = HistoryEntryModel(**item)
            history.append(entry)
        except (KeyError, TypeError, ValueError) as e:
            logger.warning(f"Skipping invalid history entry: {e}")
            continue

    logger.info(f"Loaded {len(history)} history entries from storage")
    return history


def save_history(history: List[HistoryEntryModel]) -> bool:
    """Save request history to JSON storage.

    Args:
        history: List of HistoryEntryModel objects to save

    Returns:
        True if save succeeded, False otherwise
    """
    storage_dir = get_storage_dir()
    file_path = storage_dir / HISTORY_FILE

    # Enforce maximum history size
    truncated_history = history[:MAX_HISTORY_ENTRIES]

    data = [h.model_dump() for h in truncated_history]
    success = _write_json_file(file_path, data)

    if success:
        logger.info(f"Saved {len(truncated_history)} history entries to storage")

    return success


def add_to_history(entry: HistoryEntryModel) -> bool:
    """Add a new entry to request history.

    The entry is added at the beginning of the history list (most recent first).
    If history exceeds MAX_HISTORY_ENTRIES (50), oldest entries are removed.

    Args:
        entry: HistoryEntryModel to add

    Returns:
        True if save succeeded, False otherwise
    """
    history = load_history()

    # Add new entry at the beginning (most recent first)
    history.insert(0, entry)

    # Truncate to max entries
    if len(history) > MAX_HISTORY_ENTRIES:
        history = history[:MAX_HISTORY_ENTRIES]
        logger.debug(f"Truncated history to {MAX_HISTORY_ENTRIES} entries")

    return save_history(history)


def clear_history() -> bool:
    """Clear all request history.

    Returns:
        True if save succeeded, False otherwise
    """
    return save_history([])


# -----------------------------------------------------------------------------
# Bulk Operations
# -----------------------------------------------------------------------------


def save_all(
    collections: Optional[List[CollectionModel]] = None,
    environments: Optional[List[EnvironmentModel]] = None,
    history: Optional[List[HistoryEntryModel]] = None,
) -> bool:
    """Save all data at once.

    Only saves data types that are provided (not None). This is useful for
    ensuring data consistency when multiple types need to be saved together.

    Args:
        collections: Optional list of CollectionModel objects to save
        environments: Optional list of EnvironmentModel objects to save
        history: Optional list of HistoryEntryModel objects to save

    Returns:
        True if all saves succeeded, False if any failed
    """
    success = True

    if collections is not None:
        if not save_collections(collections):
            success = False
            logger.error("Failed to save collections in save_all")

    if environments is not None:
        if not save_environments(environments):
            success = False
            logger.error("Failed to save environments in save_all")

    if history is not None:
        if not save_history(history):
            success = False
            logger.error("Failed to save history in save_all")

    return success


def load_all() -> Tuple[
    List[CollectionModel], List[EnvironmentModel], List[HistoryEntryModel]
]:
    """Load all data at once.

    Returns:
        Tuple of (collections, environments, history) lists
    """
    collections = load_collections()
    environments = load_environments()
    history = load_history()

    return collections, environments, history


# -----------------------------------------------------------------------------
# Utility Functions
# -----------------------------------------------------------------------------


def storage_exists() -> bool:
    """Check if storage directory and files exist.

    Returns:
        True if storage directory exists, False otherwise
    """
    storage_dir = Path.home() / STORAGE_DIR_NAME
    return storage_dir.exists()


def get_storage_stats() -> dict:
    """Get statistics about stored data.

    Returns:
        Dictionary with counts of collections, environments, and history entries
    """
    collections = load_collections()
    environments = load_environments()
    history = load_history()

    storage_dir = get_storage_dir()

    return {
        "storage_dir": str(storage_dir),
        "collections_count": len(collections),
        "environments_count": len(environments),
        "history_count": len(history),
        "max_history": MAX_HISTORY_ENTRIES,
    }


def add_request_to_collection(
    collection_id: str, request: RequestModel
) -> Optional[CollectionModel]:
    """Add a request to an existing collection.

    Args:
        collection_id: The ID of the collection to add the request to
        request: The RequestModel to add

    Returns:
        The updated CollectionModel if successful, None if collection not found
    """
    collection = get_collection_by_id(collection_id)
    if collection is None:
        return None

    # Add request to collection
    collection.requests.append(request)

    # Save and return
    if update_collection(collection):
        return collection
    return None


def remove_request_from_collection(
    collection_id: str, request_id: str
) -> Optional[CollectionModel]:
    """Remove a request from a collection.

    Args:
        collection_id: The ID of the collection
        request_id: The ID of the request to remove

    Returns:
        The updated CollectionModel if successful, None if not found
    """
    collection = get_collection_by_id(collection_id)
    if collection is None:
        return None

    original_count = len(collection.requests)
    collection.requests = [r for r in collection.requests if r.id != request_id]

    if len(collection.requests) == original_count:
        return None

    if update_collection(collection):
        return collection
    return None
