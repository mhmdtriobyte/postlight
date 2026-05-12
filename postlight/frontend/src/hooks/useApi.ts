/**
 * Custom React hooks for API operations and common functionality.
 */

import { useCallback, useEffect } from 'react';
import { useStore } from '../store/useStore';
import * as api from '../api/client';
import type { Collection, Environment, ExportFormat } from '../types';
import { createEmptyCollection, createEmptyEnvironment } from '../types';
import toast from 'react-hot-toast';

/**
 * Hook for keyboard shortcuts
 */
export function useKeyboardShortcuts() {
  const { sendRequest, createNewRequest, setActiveModal } = useStore();

  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      // Ctrl/Cmd + Enter: Send request
      if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
        e.preventDefault();
        sendRequest();
      }

      // Ctrl/Cmd + S: Save request
      if ((e.ctrlKey || e.metaKey) && e.key === 's') {
        e.preventDefault();
        setActiveModal('save');
      }

      // Ctrl/Cmd + N: New request
      if ((e.ctrlKey || e.metaKey) && e.key === 'n') {
        e.preventDefault();
        createNewRequest();
      }

      // Ctrl/Cmd + E: Export
      if ((e.ctrlKey || e.metaKey) && e.key === 'e') {
        e.preventDefault();
        setActiveModal('export');
      }

      // Escape: Close modal
      if (e.key === 'Escape') {
        setActiveModal(null);
      }
    };

    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [sendRequest, createNewRequest, setActiveModal]);
}

/**
 * Hook for collection operations
 */
export function useCollections() {
  const { collections, setCollections, addCollection, updateCollection, removeCollection } =
    useStore();

  const fetchCollections = useCallback(async () => {
    const data = await api.getCollections();
    setCollections(data);
  }, [setCollections]);

  const createCollection = useCallback(
    async (name: string): Promise<Collection> => {
      const newCollection = createEmptyCollection(name);
      const created = await api.createCollection(newCollection);
      addCollection(created);
      toast.success(`Collection "${name}" created`);
      return created;
    },
    [addCollection]
  );

  const saveCollection = useCallback(
    async (collection: Collection) => {
      const updated = await api.updateCollection(collection);
      updateCollection(updated);
      toast.success('Collection saved');
    },
    [updateCollection]
  );

  const deleteCollection = useCallback(
    async (id: string) => {
      await api.deleteCollection(id);
      removeCollection(id);
      toast.success('Collection deleted');
    },
    [removeCollection]
  );

  return {
    collections,
    fetchCollections,
    createCollection,
    saveCollection,
    deleteCollection,
  };
}

/**
 * Hook for environment operations
 */
export function useEnvironments() {
  const {
    environments,
    activeEnvironment,
    setEnvironments,
    setActiveEnvironment,
    addEnvironment,
    updateEnvironmentInStore,
    removeEnvironment,
  } = useStore();

  const fetchEnvironments = useCallback(async () => {
    const [envs, active] = await Promise.all([
      api.getEnvironments(),
      api.getActiveEnvironment(),
    ]);
    setEnvironments(envs);
    setActiveEnvironment(active);
  }, [setEnvironments, setActiveEnvironment]);

  const createEnvironment = useCallback(
    async (name: string, variables: Record<string, string> = {}): Promise<Environment> => {
      const newEnv = createEmptyEnvironment(name);
      newEnv.variables = variables;
      const created = await api.createEnvironment(newEnv);
      addEnvironment(created);
      toast.success(`Environment "${name}" created`);
      return created;
    },
    [addEnvironment]
  );

  const saveEnvironment = useCallback(
    async (environment: Environment) => {
      const updated = await api.updateEnvironment(environment);
      updateEnvironmentInStore(updated);
      toast.success('Environment saved');
    },
    [updateEnvironmentInStore]
  );

  const deleteEnvironment = useCallback(
    async (id: string) => {
      await api.deleteEnvironment(id);
      removeEnvironment(id);
      toast.success('Environment deleted');
    },
    [removeEnvironment]
  );

  const activateEnvironment = useCallback(
    async (environment: Environment | null) => {
      if (environment) {
        await api.activateEnvironment(environment.id);
        setActiveEnvironment(environment);
        toast.success(`Switched to ${environment.name}`);
      } else {
        await api.deactivateAllEnvironments();
        setActiveEnvironment(null);
        toast.success('No environment selected');
      }
    },
    [setActiveEnvironment]
  );

  return {
    environments,
    activeEnvironment,
    fetchEnvironments,
    createEnvironment,
    saveEnvironment,
    deleteEnvironment,
    activateEnvironment,
  };
}

/**
 * Hook for history operations
 */
export function useHistory() {
  const { history, setHistory, clearHistoryState } = useStore();

  const fetchHistory = useCallback(
    async (limit?: number) => {
      const data = await api.getHistory(limit);
      setHistory(data);
    },
    [setHistory]
  );

  const clearHistory = useCallback(async () => {
    await api.clearHistory();
    clearHistoryState();
    toast.success('History cleared');
  }, [clearHistoryState]);

  return {
    history,
    fetchHistory,
    clearHistory,
  };
}

/**
 * Hook for request operations
 */
export function useRequest() {
  const {
    currentRequest,
    currentResponse,
    currentCollectionId,
    isSending,
    setCurrentRequest,
    updateCurrentRequest,
    setCurrentCollectionId,
    sendRequest,
    saveCurrentRequest,
    exportCurrentRequest,
    createNewRequest,
  } = useStore();

  const selectRequest = useCallback(
    (request: Request, collectionId: string) => {
      setCurrentRequest(request);
      setCurrentCollectionId(collectionId);
    },
    [setCurrentRequest, setCurrentCollectionId]
  );

  const handleSend = useCallback(async () => {
    if (!currentRequest.url) {
      toast.error('Please enter a URL');
      return;
    }
    await sendRequest();
  }, [currentRequest.url, sendRequest]);

  const handleSave = useCallback(
    async (collectionId: string, name: string) => {
      try {
        await saveCurrentRequest(collectionId, name);
        toast.success(`Saved "${name}"`);
      } catch (error) {
        toast.error('Failed to save request');
        throw error;
      }
    },
    [saveCurrentRequest]
  );

  const handleExport = useCallback(
    async (format: ExportFormat): Promise<string> => {
      try {
        const code = await exportCurrentRequest(format);
        return code;
      } catch (error) {
        toast.error('Failed to export request');
        throw error;
      }
    },
    [exportCurrentRequest]
  );

  return {
    currentRequest,
    currentResponse,
    currentCollectionId,
    isSending,
    selectRequest,
    updateRequest: updateCurrentRequest,
    sendRequest: handleSend,
    saveRequest: handleSave,
    exportRequest: handleExport,
    createNewRequest,
  };
}

/**
 * Hook for copying to clipboard
 */
export function useClipboard() {
  const copyToClipboard = useCallback(async (text: string, successMessage?: string) => {
    try {
      await navigator.clipboard.writeText(text);
      toast.success(successMessage || 'Copied to clipboard');
      return true;
    } catch (error) {
      toast.error('Failed to copy to clipboard');
      return false;
    }
  }, []);

  return { copyToClipboard };
}

/**
 * Type import for Request (needed for useRequest hook)
 */
import type { Request } from '../types';
