/**
 * Zustand store for Postlight application state management.
 * Centralizes all app state and provides actions for state mutations.
 */

import { create } from 'zustand';
import type {
  Request,
  Response,
  Collection,
  Environment,
  HistoryEntry,
  ExportFormat,
} from '../types';
import { createEmptyRequest } from '../types';
import * as api from '../api/client';

/**
 * Modal state types
 */
export type ModalType = 'save' | 'export' | 'environment' | 'newCollection' | 'newFolder' | null;

/**
 * Application state interface
 */
interface AppState {
  // Current request being edited
  currentRequest: Request;
  currentCollectionId: string | null;

  // Response from last request execution
  currentResponse: Response | null;

  // Loading states
  isLoading: boolean;
  isSending: boolean;

  // Collections
  collections: Collection[];

  // Environments
  environments: Environment[];
  activeEnvironment: Environment | null;

  // History
  history: HistoryEntry[];

  // UI state
  isSidebarOpen: boolean;
  sidebarView: 'collections' | 'history';
  activeModal: ModalType;

  // Request panel state
  requestTab: 'headers' | 'params' | 'body';

  // Response panel state
  responseTab: 'body' | 'headers' | 'info';

  // Actions
  setCurrentRequest: (request: Request) => void;
  updateCurrentRequest: (updates: Partial<Request>) => void;
  setCurrentCollectionId: (id: string | null) => void;
  setCurrentResponse: (response: Response | null) => void;
  setIsLoading: (loading: boolean) => void;
  setIsSending: (sending: boolean) => void;

  // Collection actions
  setCollections: (collections: Collection[]) => void;
  addCollection: (collection: Collection) => void;
  updateCollection: (collection: Collection) => void;
  removeCollection: (id: string) => void;

  // Environment actions
  setEnvironments: (environments: Environment[]) => void;
  setActiveEnvironment: (environment: Environment | null) => void;
  addEnvironment: (environment: Environment) => void;
  updateEnvironmentInStore: (environment: Environment) => void;
  removeEnvironment: (id: string) => void;

  // History actions
  setHistory: (history: HistoryEntry[]) => void;
  addToHistory: (entry: HistoryEntry) => void;
  clearHistoryState: () => void;

  // UI actions
  toggleSidebar: () => void;
  setSidebarView: (view: 'collections' | 'history') => void;
  setActiveModal: (modal: ModalType) => void;
  setRequestTab: (tab: 'headers' | 'params' | 'body') => void;
  setResponseTab: (tab: 'body' | 'headers' | 'info') => void;

  // API actions
  loadInitialData: () => Promise<void>;
  sendRequest: () => Promise<void>;
  saveCurrentRequest: (collectionId: string, name: string) => Promise<void>;
  exportCurrentRequest: (format: ExportFormat) => Promise<string>;
  createNewRequest: () => void;
}

/**
 * Create the Zustand store
 */
export const useStore = create<AppState>((set, get) => ({
  // Initial state
  currentRequest: createEmptyRequest(),
  currentCollectionId: null,
  currentResponse: null,
  isLoading: false,
  isSending: false,
  collections: [],
  environments: [],
  activeEnvironment: null,
  history: [],
  isSidebarOpen: true,
  sidebarView: 'collections',
  activeModal: null,
  requestTab: 'params',
  responseTab: 'body',

  // Request actions
  setCurrentRequest: (request) => set({ currentRequest: request }),

  updateCurrentRequest: (updates) =>
    set((state) => ({
      currentRequest: {
        ...state.currentRequest,
        ...updates,
        updated_at: new Date().toISOString(),
      },
    })),

  setCurrentCollectionId: (id) => set({ currentCollectionId: id }),

  setCurrentResponse: (response) => set({ currentResponse: response }),

  setIsLoading: (loading) => set({ isLoading: loading }),

  setIsSending: (sending) => set({ isSending: sending }),

  // Collection actions
  setCollections: (collections) => set({ collections }),

  addCollection: (collection) =>
    set((state) => ({
      collections: [...state.collections, collection],
    })),

  updateCollection: (collection) =>
    set((state) => ({
      collections: state.collections.map((c) =>
        c.id === collection.id ? collection : c
      ),
    })),

  removeCollection: (id) =>
    set((state) => ({
      collections: state.collections.filter((c) => c.id !== id),
    })),

  // Environment actions
  setEnvironments: (environments) => set({ environments }),

  setActiveEnvironment: (environment) => set({ activeEnvironment: environment }),

  addEnvironment: (environment) =>
    set((state) => ({
      environments: [...state.environments, environment],
    })),

  updateEnvironmentInStore: (environment) =>
    set((state) => ({
      environments: state.environments.map((e) =>
        e.id === environment.id ? environment : e
      ),
    })),

  removeEnvironment: (id) =>
    set((state) => ({
      environments: state.environments.filter((e) => e.id !== id),
      activeEnvironment:
        state.activeEnvironment?.id === id ? null : state.activeEnvironment,
    })),

  // History actions
  setHistory: (history) => set({ history }),

  addToHistory: (entry) =>
    set((state) => ({
      history: [entry, ...state.history].slice(0, 100), // Keep last 100 entries
    })),

  clearHistoryState: () => set({ history: [] }),

  // UI actions
  toggleSidebar: () => set((state) => ({ isSidebarOpen: !state.isSidebarOpen })),

  setSidebarView: (view) => set({ sidebarView: view }),

  setActiveModal: (modal) => set({ activeModal: modal }),

  setRequestTab: (tab) => set({ requestTab: tab }),

  setResponseTab: (tab) => set({ responseTab: tab }),

  // API actions
  loadInitialData: async () => {
    set({ isLoading: true });
    try {
      const [collections, environments, history, activeEnv] = await Promise.all([
        api.getCollections(),
        api.getEnvironments(),
        api.getHistory(50),
        api.getActiveEnvironment(),
      ]);

      set({
        collections,
        environments,
        history,
        activeEnvironment: activeEnv,
        isLoading: false,
      });
    } catch (error) {
      console.error('Failed to load initial data:', error);
      set({ isLoading: false });
    }
  },

  sendRequest: async () => {
    const { currentRequest, activeEnvironment } = get();

    if (!currentRequest.url) {
      return;
    }

    set({ isSending: true, currentResponse: null });

    try {
      const variables = activeEnvironment?.variables || {};
      const response = await api.executeRequest(currentRequest, variables);

      set({ currentResponse: response, isSending: false });

      // Add to history
      const historyEntry: HistoryEntry = {
        id: crypto.randomUUID(),
        request: currentRequest,
        response,
        timestamp: new Date().toISOString(),
      };
      get().addToHistory(historyEntry);
    } catch (error) {
      console.error('Request failed:', error);
      set({
        isSending: false,
        currentResponse: {
          status_code: 0,
          status_text: 'Error',
          headers: {},
          body: JSON.stringify({ error: String(error) }, null, 2),
          elapsed_ms: 0,
          size_bytes: 0,
          timestamp: new Date().toISOString(),
        },
      });
    }
  },

  saveCurrentRequest: async (collectionId, name) => {
    const { currentRequest } = get();

    const requestToSave: Request = {
      ...currentRequest,
      name,
      updated_at: new Date().toISOString(),
    };

    try {
      const updatedCollection = await api.saveRequest(collectionId, requestToSave);
      get().updateCollection(updatedCollection);
      set({
        currentRequest: requestToSave,
        currentCollectionId: collectionId,
      });
    } catch (error) {
      console.error('Failed to save request:', error);
      throw error;
    }
  },

  exportCurrentRequest: async (format) => {
    const { currentRequest, activeEnvironment } = get();
    const variables = activeEnvironment?.variables || {};
    return api.exportRequest(currentRequest, format, variables);
  },

  createNewRequest: () => {
    set({
      currentRequest: createEmptyRequest(),
      currentResponse: null,
      currentCollectionId: null,
    });
  },
}));

export default useStore;
