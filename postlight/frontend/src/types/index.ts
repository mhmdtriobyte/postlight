/**
 * TypeScript interfaces matching backend Pydantic models.
 * These types define the shape of data exchanged with the API.
 */

// HTTP Methods supported by the API tester
export type HttpMethod = 'GET' | 'POST' | 'PUT' | 'DELETE' | 'PATCH' | 'HEAD' | 'OPTIONS';

// Body content types
export type ContentType = 'none' | 'json' | 'form-data' | 'raw';

// Export formats
export type ExportFormat = 'curl' | 'python' | 'javascript' | 'nodejs';

/**
 * HTTP header key-value pair with enabled state.
 */
export interface Header {
  key: string;
  value: string;
  enabled: boolean;
}

/**
 * URL query parameter with enabled state.
 */
export interface QueryParam {
  key: string;
  value: string;
  enabled: boolean;
}

/**
 * Request body with content type information.
 */
export interface RequestBody {
  content_type: ContentType;
  content: string;
}

/**
 * API request model containing all request configuration.
 */
export interface Request {
  id: string;
  name: string;
  method: HttpMethod;
  url: string;
  headers: Header[];
  params: QueryParam[];
  body: RequestBody;
  folder_id: string | null;
  created_at: string;
  updated_at: string;
}

/**
 * API response model containing response data.
 */
export interface Response {
  status_code: number;
  status_text: string;
  headers: Record<string, string>;
  body: string;
  elapsed_ms: number;
  size_bytes: number;
  timestamp: string;
}

/**
 * Collection folder for organizing requests.
 */
export interface Folder {
  id: string;
  name: string;
  parent_id: string | null;
  created_at: string;
}

/**
 * Collection containing folders and requests.
 */
export interface Collection {
  id: string;
  name: string;
  folders: Folder[];
  requests: Request[];
  created_at: string;
}

/**
 * Environment with variable key-value pairs.
 */
export interface Environment {
  id: string;
  name: string;
  variables: Record<string, string>;
  is_active: boolean;
  created_at: string;
}

/**
 * History entry linking a request with its response.
 */
export interface HistoryEntry {
  id: string;
  request: Request;
  response: Response | null;
  timestamp: string;
}

// API Request/Response Payloads

/**
 * Payload for executing an HTTP request.
 */
export interface ExecuteRequestPayload {
  request: Request;
  variables: Record<string, string>;
  timeout: number;
}

/**
 * Payload for exporting a request to code.
 */
export interface ExportRequestPayload {
  request: Request;
  variables: Record<string, string>;
  format: ExportFormat;
}

/**
 * Payload for saving a request to a collection.
 */
export interface SaveRequestPayload {
  collection_id: string;
  request: Request;
}

// API Response Types

/**
 * Generic success response from API.
 */
export interface SuccessResponse {
  success: boolean;
  message: string;
}

/**
 * Response from request execution.
 */
export interface ExecuteResponse {
  success: boolean;
  response: Response;
}

/**
 * Response from code export.
 */
export interface ExportResponse {
  success: boolean;
  code: string;
  format: ExportFormat;
}

/**
 * Response containing list of collections.
 */
export interface CollectionListResponse {
  success: boolean;
  collections: Collection[];
}

/**
 * Response containing a single collection.
 */
export interface CollectionResponse {
  success: boolean;
  collection: Collection;
}

/**
 * Response containing list of environments.
 */
export interface EnvironmentListResponse {
  success: boolean;
  environments: Environment[];
}

/**
 * Response containing a single environment.
 */
export interface EnvironmentResponse {
  success: boolean;
  environment: Environment;
}

/**
 * Response containing request history.
 */
export interface HistoryListResponse {
  success: boolean;
  history: HistoryEntry[];
}

// UI-specific types

/**
 * Tab types for the request panel.
 */
export type RequestTab = 'headers' | 'params' | 'body';

/**
 * Tab types for the response panel.
 */
export type ResponseTab = 'body' | 'headers' | 'info';

/**
 * Sidebar view modes.
 */
export type SidebarView = 'collections' | 'history';

/**
 * Key-value item for headers/params editor with ID for React keys.
 */
export interface KeyValueItem {
  id: string;
  key: string;
  value: string;
  enabled: boolean;
}

/**
 * Method color mapping type for text colors.
 */
export const METHOD_COLORS: Record<HttpMethod, string> = {
  GET: 'text-method-get',
  POST: 'text-method-post',
  PUT: 'text-method-put',
  DELETE: 'text-method-delete',
  PATCH: 'text-method-patch',
  HEAD: 'text-method-head',
  OPTIONS: 'text-method-options',
};

/**
 * Method background color mapping type.
 */
export const METHOD_BG_COLORS: Record<HttpMethod, string> = {
  GET: 'bg-method-get/20',
  POST: 'bg-method-post/20',
  PUT: 'bg-method-put/20',
  DELETE: 'bg-method-delete/20',
  PATCH: 'bg-method-patch/20',
  HEAD: 'bg-method-head/20',
  OPTIONS: 'bg-method-options/20',
};

/**
 * HTTP methods list.
 */
export const HTTP_METHODS: HttpMethod[] = ['GET', 'POST', 'PUT', 'DELETE', 'PATCH', 'HEAD', 'OPTIONS'];

/**
 * Content types list.
 */
export const CONTENT_TYPES: { value: ContentType; label: string }[] = [
  { value: 'none', label: 'None' },
  { value: 'json', label: 'JSON' },
  { value: 'form-data', label: 'Form Data' },
  { value: 'raw', label: 'Raw' },
];

/**
 * Export formats list.
 */
export const EXPORT_FORMATS: { value: ExportFormat; label: string }[] = [
  { value: 'curl', label: 'cURL' },
  { value: 'python', label: 'Python (requests)' },
  { value: 'javascript', label: 'JavaScript (fetch)' },
  { value: 'nodejs', label: 'Node.js (axios)' },
];

/**
 * Create a new empty request.
 */
export function createEmptyRequest(): Request {
  return {
    id: crypto.randomUUID(),
    name: 'New Request',
    method: 'GET',
    url: '',
    headers: [],
    params: [],
    body: {
      content_type: 'none',
      content: '',
    },
    folder_id: null,
    created_at: new Date().toISOString(),
    updated_at: new Date().toISOString(),
  };
}

/**
 * Create a new empty collection.
 */
export function createEmptyCollection(name: string = 'New Collection'): Collection {
  return {
    id: crypto.randomUUID(),
    name,
    folders: [],
    requests: [],
    created_at: new Date().toISOString(),
  };
}

/**
 * Create a new empty environment.
 */
export function createEmptyEnvironment(name: string = 'New Environment'): Environment {
  return {
    id: crypto.randomUUID(),
    name,
    variables: {},
    is_active: false,
    created_at: new Date().toISOString(),
  };
}

/**
 * Create a new key-value item.
 */
export function createKeyValueItem(key: string = '', value: string = ''): KeyValueItem {
  return {
    id: crypto.randomUUID(),
    key,
    value,
    enabled: true,
  };
}

/**
 * Convert KeyValueItem array to Header array (backend format).
 */
export function keyValueToHeaders(items: KeyValueItem[]): Header[] {
  return items.map(item => ({
    key: item.key,
    value: item.value,
    enabled: item.enabled,
  }));
}

/**
 * Convert KeyValueItem array to QueryParam array (backend format).
 */
export function keyValueToParams(items: KeyValueItem[]): QueryParam[] {
  return items.map(item => ({
    key: item.key,
    value: item.value,
    enabled: item.enabled,
  }));
}

/**
 * Convert Header array to KeyValueItem array (frontend format).
 */
export function headersToKeyValue(headers: Header[]): KeyValueItem[] {
  return headers.map(header => ({
    id: crypto.randomUUID(),
    key: header.key,
    value: header.value,
    enabled: header.enabled,
  }));
}

/**
 * Convert QueryParam array to KeyValueItem array (frontend format).
 */
export function paramsToKeyValue(params: QueryParam[]): KeyValueItem[] {
  return params.map(param => ({
    id: crypto.randomUUID(),
    key: param.key,
    value: param.value,
    enabled: param.enabled,
  }));
}
