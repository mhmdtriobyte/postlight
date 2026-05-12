/**
 * Sidebar component with collections tree and history view.
 */

import React, { useState, useCallback } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
  ChevronRight,
  ChevronDown,
  Folder,
  FolderOpen,
  Plus,
  Search,
  MoreVertical,
  FileJson,
  History,
  Settings,
  Trash2,
} from 'lucide-react';
import { useStore } from '../store/useStore';
import { useCollections, useHistory } from '../hooks/useApi';
import MethodBadge from './MethodBadge';
import type { Collection, Request, HistoryEntry } from '../types';
import { createEmptyCollection, createEmptyRequest } from '../types';

// Tree Node Component
interface TreeNodeProps {
  name: string;
  type: 'collection' | 'folder' | 'request';
  method?: Request['method'];
  isSelected?: boolean;
  isExpanded?: boolean;
  hasChildren?: boolean;
  level?: number;
  onSelect?: () => void;
  onToggle?: () => void;
  onContextMenu?: (e: React.MouseEvent) => void;
}

const TreeNode: React.FC<TreeNodeProps> = ({
  name,
  type,
  method,
  isSelected = false,
  isExpanded = false,
  hasChildren = false,
  level = 0,
  onSelect,
  onToggle,
  onContextMenu,
}) => {
  const handleClick = () => {
    if (type === 'request') {
      onSelect?.();
    } else {
      onToggle?.();
    }
  };

  const getIcon = () => {
    if (type === 'collection') {
      return isExpanded ? (
        <FolderOpen size={16} className="text-accent" />
      ) : (
        <Folder size={16} className="text-accent" />
      );
    }
    if (type === 'folder') {
      return isExpanded ? (
        <FolderOpen size={14} className="text-dark-300" />
      ) : (
        <Folder size={14} className="text-dark-300" />
      );
    }
    return <FileJson size={14} className="text-dark-400" />;
  };

  return (
    <motion.div
      onClick={handleClick}
      onContextMenu={onContextMenu}
      whileHover={{ backgroundColor: 'rgba(255, 255, 255, 0.03)' }}
      className={`group flex items-center gap-2 px-2 py-1.5 cursor-pointer rounded-md mx-1 transition-colors ${
        isSelected
          ? 'bg-accent/10 border-l-2 border-accent'
          : 'hover:bg-dark-hover'
      }`}
      style={{ paddingLeft: `${level * 12 + 8}px` }}
    >
      {/* Expand Arrow */}
      {(type === 'collection' || type === 'folder') && (
        <span className="text-dark-500 w-3 flex-shrink-0">
          {hasChildren && (isExpanded ? <ChevronDown size={12} /> : <ChevronRight size={12} />)}
        </span>
      )}

      {/* Icon */}
      <span className="flex-shrink-0">{getIcon()}</span>

      {/* Method Badge */}
      {type === 'request' && method && (
        <span className="flex-shrink-0">
          <MethodBadge method={method} size="sm" />
        </span>
      )}

      {/* Name */}
      <span
        className={`flex-1 text-sm truncate ${
          type === 'collection' ? 'font-medium text-dark-100' : 'text-dark-200'
        }`}
      >
        {name}
      </span>

      {/* More Options */}
      <motion.button
        whileHover={{ scale: 1.1 }}
        whileTap={{ scale: 0.9 }}
        onClick={(e) => {
          e.stopPropagation();
          onContextMenu?.(e);
        }}
        className="opacity-0 group-hover:opacity-100 p-1 text-dark-500 hover:text-dark-300 rounded"
      >
        <MoreVertical size={12} />
      </motion.button>
    </motion.div>
  );
};

// Collection Tree Component
interface CollectionTreeProps {
  collection: Collection;
  selectedRequestId?: string;
  expandedIds: Set<string>;
  onToggle: (id: string) => void;
  onSelectRequest: (request: Request, collectionId: string) => void;
}

const CollectionTree: React.FC<CollectionTreeProps> = ({
  collection,
  selectedRequestId,
  expandedIds,
  onToggle,
  onSelectRequest,
}) => {
  const isExpanded = expandedIds.has(collection.id);
  const hasChildren = collection.requests.length > 0 || collection.folders.length > 0;

  return (
    <div>
      <TreeNode
        name={collection.name}
        type="collection"
        isExpanded={isExpanded}
        hasChildren={hasChildren}
        onToggle={() => onToggle(collection.id)}
        level={0}
      />
      <AnimatePresence>
        {isExpanded && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
            exit={{ opacity: 0, height: 0 }}
            transition={{ duration: 0.15 }}
          >
            {collection.requests.map((request) => (
              <TreeNode
                key={request.id}
                name={request.name}
                type="request"
                method={request.method}
                level={1}
                isSelected={selectedRequestId === request.id}
                onSelect={() => onSelectRequest(request, collection.id)}
              />
            ))}
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
};

// History Entry Component
interface HistoryItemProps {
  entry: HistoryEntry;
  isSelected: boolean;
  onSelect: () => void;
}

const HistoryItem: React.FC<HistoryItemProps> = ({ entry, isSelected, onSelect }) => {
  const formatTime = (timestamp: string) => {
    const date = new Date(timestamp);
    const now = new Date();
    const diff = now.getTime() - date.getTime();

    if (diff < 60000) return 'Just now';
    if (diff < 3600000) return `${Math.floor(diff / 60000)}m ago`;
    if (diff < 86400000) return `${Math.floor(diff / 3600000)}h ago`;
    return date.toLocaleDateString();
  };

  return (
    <motion.div
      onClick={onSelect}
      whileHover={{ backgroundColor: 'rgba(255, 255, 255, 0.03)' }}
      className={`flex items-center gap-2 px-3 py-2 cursor-pointer rounded-md mx-1 transition-colors ${
        isSelected ? 'bg-accent/10' : 'hover:bg-dark-hover'
      }`}
    >
      <MethodBadge method={entry.request.method} size="sm" />
      <div className="flex-1 min-w-0">
        <p className="text-sm text-dark-200 truncate">{entry.request.url || 'No URL'}</p>
        <p className="text-xs text-dark-500">{formatTime(entry.timestamp)}</p>
      </div>
      {entry.response && (
        <span
          className={`text-xs font-mono ${
            entry.response.status_code >= 200 && entry.response.status_code < 300
              ? 'text-green-500'
              : entry.response.status_code >= 400
              ? 'text-red-500'
              : 'text-dark-400'
          }`}
        >
          {entry.response.status_code}
        </span>
      )}
    </motion.div>
  );
};

// Main Sidebar Component
const Sidebar: React.FC = () => {
  const {
    collections,
    currentRequest,
    currentCollectionId,
    history,
    sidebarView,
    setSidebarView,
    setCurrentRequest,
    setCurrentCollectionId,
    addCollection,
  } = useStore();

  const { createCollection } = useCollections();
  const { clearHistory } = useHistory();

  const [searchQuery, setSearchQuery] = useState('');
  const [expandedIds, setExpandedIds] = useState<Set<string>>(new Set());

  const handleToggle = useCallback((id: string) => {
    setExpandedIds((prev) => {
      const next = new Set(prev);
      if (next.has(id)) {
        next.delete(id);
      } else {
        next.add(id);
      }
      return next;
    });
  }, []);

  const handleSelectRequest = useCallback(
    (request: Request, collectionId: string) => {
      setCurrentRequest(request);
      setCurrentCollectionId(collectionId);
    },
    [setCurrentRequest, setCurrentCollectionId]
  );

  const handleSelectHistoryEntry = useCallback(
    (entry: HistoryEntry) => {
      setCurrentRequest(entry.request);
      setCurrentCollectionId(null);
    },
    [setCurrentRequest, setCurrentCollectionId]
  );

  const handleCreateCollection = async () => {
    const name = prompt('Enter collection name:');
    if (name?.trim()) {
      await createCollection(name.trim());
    }
  };

  // Filter collections based on search
  const filteredCollections = searchQuery
    ? collections.filter(
        (c) =>
          c.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
          c.requests.some((r) =>
            r.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
            r.url.toLowerCase().includes(searchQuery.toLowerCase())
          )
      )
    : collections;

  // Filter history based on search
  const filteredHistory = searchQuery
    ? history.filter(
        (h) =>
          h.request.url.toLowerCase().includes(searchQuery.toLowerCase()) ||
          h.request.method.toLowerCase().includes(searchQuery.toLowerCase())
      )
    : history;

  return (
    <div className="flex flex-col h-full bg-dark-panel">
      {/* Header */}
      <div className="flex items-center justify-between px-4 py-3 border-b border-dark-border">
        <h2 className="text-sm font-semibold text-dark-100">Explorer</h2>
        <motion.button
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          onClick={handleCreateCollection}
          className="p-1.5 text-dark-400 hover:text-accent hover:bg-dark-hover rounded transition-colors"
          title="New Collection"
        >
          <Plus size={16} />
        </motion.button>
      </div>

      {/* Search */}
      <div className="px-3 py-2 border-b border-dark-border">
        <div className="relative">
          <Search
            size={14}
            className="absolute left-2.5 top-1/2 -translate-y-1/2 text-dark-500"
          />
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Search..."
            className="w-full pl-8 pr-3 py-1.5 text-sm bg-dark-input border border-dark-border rounded-md text-dark-100 placeholder-dark-500 focus:outline-none focus:border-accent transition-colors"
          />
        </div>
      </div>

      {/* Tabs */}
      <div className="flex border-b border-dark-border">
        <button
          onClick={() => setSidebarView('collections')}
          className={`flex-1 flex items-center justify-center gap-2 px-4 py-2 text-sm font-medium transition-colors ${
            sidebarView === 'collections'
              ? 'text-accent border-b-2 border-accent'
              : 'text-dark-400 hover:text-dark-200'
          }`}
        >
          <Folder size={14} />
          Collections
        </button>
        <button
          onClick={() => setSidebarView('history')}
          className={`flex-1 flex items-center justify-center gap-2 px-4 py-2 text-sm font-medium transition-colors ${
            sidebarView === 'history'
              ? 'text-accent border-b-2 border-accent'
              : 'text-dark-400 hover:text-dark-200'
          }`}
        >
          <History size={14} />
          History
        </button>
      </div>

      {/* Content */}
      <div className="flex-1 overflow-y-auto py-2">
        {/* Collections View */}
        {sidebarView === 'collections' && (
          <>
            {filteredCollections.length === 0 ? (
              <div className="flex flex-col items-center justify-center py-8 px-4 text-center">
                <Folder size={32} className="text-dark-500 mb-2" />
                <p className="text-dark-400 text-sm mb-3">No collections yet</p>
                <motion.button
                  whileHover={{ scale: 1.02 }}
                  whileTap={{ scale: 0.98 }}
                  onClick={handleCreateCollection}
                  className="flex items-center gap-2 px-3 py-1.5 text-sm bg-accent text-white rounded-md hover:bg-accent-600 transition-colors"
                >
                  <Plus size={14} />
                  Create Collection
                </motion.button>
              </div>
            ) : (
              filteredCollections.map((collection) => (
                <CollectionTree
                  key={collection.id}
                  collection={collection}
                  selectedRequestId={currentRequest?.id}
                  expandedIds={expandedIds}
                  onToggle={handleToggle}
                  onSelectRequest={handleSelectRequest}
                />
              ))
            )}
          </>
        )}

        {/* History View */}
        {sidebarView === 'history' && (
          <>
            {filteredHistory.length === 0 ? (
              <div className="flex flex-col items-center justify-center py-8 px-4 text-center">
                <History size={32} className="text-dark-500 mb-2" />
                <p className="text-dark-400 text-sm">No history yet</p>
                <p className="text-dark-500 text-xs mt-1">Sent requests will appear here</p>
              </div>
            ) : (
              <>
                <div className="flex items-center justify-end px-3 mb-2">
                  <button
                    onClick={clearHistory}
                    className="flex items-center gap-1 text-xs text-dark-500 hover:text-red-500 transition-colors"
                  >
                    <Trash2 size={12} />
                    Clear
                  </button>
                </div>
                {filteredHistory.map((entry) => (
                  <HistoryItem
                    key={entry.id}
                    entry={entry}
                    isSelected={currentRequest?.id === entry.request.id}
                    onSelect={() => handleSelectHistoryEntry(entry)}
                  />
                ))}
              </>
            )}
          </>
        )}
      </div>

      {/* Footer */}
      <div className="border-t border-dark-border px-3 py-2">
        <button className="flex items-center gap-2 w-full px-2 py-1.5 text-sm text-dark-400 hover:text-dark-200 hover:bg-dark-hover rounded transition-colors">
          <Settings size={14} />
          Settings
        </button>
      </div>
    </div>
  );
};

export default Sidebar;
