/**
 * API client for backend communication.
 * Handles all HTTP requests to the Postlight backend API.
 */

import axios, { AxiosInstance, AxiosError } from 'axios';
import type {
  Request,
  Response,
  Collection,
  Environment,
  HistoryEntry,
  ExportFormat,
  ExecuteResponse,
  ExportResponse,
  CollectionListResponse,
  CollectionResponse,
  EnvironmentListResponse,
  EnvironmentResponse,
  HistoryListResponse,
  SuccessResponse,
} from '../types';

// API base URL - defaults to localhost:8000
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';

// Create axios instance with default configuration
const apiClient: AxiosInstance = axios.create({
  baseURL: API_BASE_URL,
  timeout: 60000, // 60 seconds for long requests
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor for logging
apiClient.interceptors.request.use(
  (config) => {
    if (import.meta.env.DEV) {
      console.log(`[API] ${config.method?.toUpperCase()} ${config.url}`);
    }
    return config;
  },
  (error) => {
    console.error('[API] Request error:', error);
    return Promise.reject(error);
  }
);

// Response interceptor for error handling
apiClient.interceptors.response.use(
  (response) => response,
  (error: AxiosError) => {
    console.error('[API] Response error:', error.message);
    return Promise.reject(error);
  }
);

// ============================================================================
// Request Execution
// ============================================================================

/**
 * Execute an HTTP request through the backend proxy.
 */
export async function executeRequest(
  request: Request,
  variables: Record<string, string> = {},
  timeout: number = 30.0
): Promise<Response> {
  try {
    const response = await apiClient.post<ExecuteResponse>('/execute', {
      request,
      variables,
      timeout,
    });

    return response.data.response;
  } catch (error) {
    if (axios.isAxiosError(error)) {
      const axiosError = error as AxiosError<{ detail?: string }>;

      // Return error as a Response object
      return {
        status_code: axiosError.response?.status || 0,
        status_text: axiosError.response?.statusText || 'Network Error',
        headers: {},
        body: JSON.stringify({
          error: axiosError.response?.data?.detail || axiosError.message || 'Request failed',
        }, null, 2),
        elapsed_ms: 0,
        size_bytes: 0,
        timestamp: new Date().toISOString(),
      };
    }
    throw error;
  }
}

// ============================================================================
// Code Export
// ============================================================================

/**
 * Export a request to various code formats.
 */
export async function exportRequest(
  request: Request,
  format: ExportFormat,
  variables: Record<string, string> = {}
): Promise<string> {
  try {
    const response = await apiClient.post<ExportResponse>('/export', {
      request,
      variables,
      format,
    });
    return response.data.code;
  } catch (error) {
    console.error('[API] Export error:', error);
    throw error;
  }
}

// ============================================================================
// Collections CRUD
// ============================================================================

/**
 * Get all collections.
 */
export async function getCollections(): Promise<Collection[]> {
  try {
    const response = await apiClient.get<CollectionListResponse>('/collections');
    return response.data.collections;
  } catch (error) {
    console.error('[API] Get collections error:', error);
    return [];
  }
}

/**
 * Get a single collection by ID.
 */
export async function getCollection(id: string): Promise<Collection | null> {
  try {
    const response = await apiClient.get<CollectionResponse>(`/collections/${id}`);
    return response.data.collection;
  } catch (error) {
    console.error('[API] Get collection error:', error);
    return null;
  }
}

/**
 * Create a new collection.
 */
export async function createCollection(collection: Collection): Promise<Collection> {
  const response = await apiClient.post<CollectionResponse>('/collections', collection);
  return response.data.collection;
}

/**
 * Update an existing collection.
 */
export async function updateCollection(collection: Collection): Promise<Collection> {
  const response = await apiClient.put<CollectionResponse>(
    `/collections/${collection.id}`,
    collection
  );
  return response.data.collection;
}

/**
 * Delete a collection.
 */
export async function deleteCollection(id: string): Promise<void> {
  await apiClient.delete(`/collections/${id}`);
}

/**
 * Add a request to a collection.
 */
export async function addRequestToCollection(
  collectionId: string,
  request: Request
): Promise<Collection> {
  const response = await apiClient.post<CollectionResponse>(
    `/collections/${collectionId}/requests`,
    request
  );
  return response.data.collection;
}

/**
 * Remove a request from a collection.
 */
export async function removeRequestFromCollection(
  collectionId: string,
  requestId: string
): Promise<Collection> {
  const response = await apiClient.delete<CollectionResponse>(
    `/collections/${collectionId}/requests/${requestId}`
  );
  return response.data.collection;
}

/**
 * Save a request to a collection (convenience method).
 */
export async function saveRequest(
  collectionId: string,
  request: Request
): Promise<Collection> {
  const response = await apiClient.post<CollectionResponse>('/save-request', {
    collection_id: collectionId,
    request,
  });
  return response.data.collection;
}

// ============================================================================
// Environments CRUD
// ============================================================================

/**
 * Get all environments.
 */
export async function getEnvironments(): Promise<Environment[]> {
  try {
    const response = await apiClient.get<EnvironmentListResponse>('/environments');
    return response.data.environments;
  } catch (error) {
    console.error('[API] Get environments error:', error);
    return [];
  }
}

/**
 * Get the active environment.
 */
export async function getActiveEnvironment(): Promise<Environment | null> {
  try {
    const response = await apiClient.get<EnvironmentResponse>('/environments/active');
    return response.data.environment;
  } catch (error) {
    // 404 means no active environment, which is valid
    return null;
  }
}

/**
 * Get a single environment by ID.
 */
export async function getEnvironment(id: string): Promise<Environment | null> {
  try {
    const response = await apiClient.get<EnvironmentResponse>(`/environments/${id}`);
    return response.data.environment;
  } catch (error) {
    console.error('[API] Get environment error:', error);
    return null;
  }
}

/**
 * Create a new environment.
 */
export async function createEnvironment(environment: Environment): Promise<Environment> {
  const response = await apiClient.post<EnvironmentResponse>('/environments', environment);
  return response.data.environment;
}

/**
 * Update an existing environment.
 */
export async function updateEnvironment(environment: Environment): Promise<Environment> {
  const response = await apiClient.put<EnvironmentResponse>(
    `/environments/${environment.id}`,
    environment
  );
  return response.data.environment;
}

/**
 * Delete an environment.
 */
export async function deleteEnvironment(id: string): Promise<void> {
  await apiClient.delete(`/environments/${id}`);
}

/**
 * Activate an environment.
 */
export async function activateEnvironment(id: string): Promise<void> {
  await apiClient.post(`/environments/${id}/activate`);
}

/**
 * Deactivate all environments.
 */
export async function deactivateAllEnvironments(): Promise<void> {
  await apiClient.post('/environments/deactivate');
}

// ============================================================================
// History
// ============================================================================

/**
 * Get request history.
 */
export async function getHistory(limit?: number, offset?: number): Promise<HistoryEntry[]> {
  try {
    const params: Record<string, number> = {};
    if (limit !== undefined) params.limit = limit;
    if (offset !== undefined) params.offset = offset;

    const response = await apiClient.get<HistoryListResponse>('/history', { params });
    return response.data.history;
  } catch (error) {
    console.error('[API] Get history error:', error);
    return [];
  }
}

/**
 * Clear all request history.
 */
export async function clearHistory(): Promise<void> {
  await apiClient.delete('/history');
}

// ============================================================================
// Health Check
// ============================================================================

/**
 * Check if the backend API is healthy.
 */
export async function healthCheck(): Promise<boolean> {
  try {
    const response = await apiClient.get('/health');
    return response.status === 200;
  } catch (error) {
    console.error('[API] Health check failed:', error);
    return false;
  }
}

// Export the axios instance for custom usage
export { apiClient };

// Default export with all API functions
export default {
  executeRequest,
  exportRequest,
  getCollections,
  getCollection,
  createCollection,
  updateCollection,
  deleteCollection,
  addRequestToCollection,
  removeRequestFromCollection,
  saveRequest,
  getEnvironments,
  getActiveEnvironment,
  getEnvironment,
  createEnvironment,
  updateEnvironment,
  deleteEnvironment,
  activateEnvironment,
  deactivateAllEnvironments,
  getHistory,
  clearHistory,
  healthCheck,
};
