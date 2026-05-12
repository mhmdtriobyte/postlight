/**
 * RequestPanel component for configuring HTTP requests.
 */

import React, { useState, useCallback, useMemo } from 'react';
import { motion } from 'framer-motion';
import { Send, ChevronDown, Settings2, List, FileCode } from 'lucide-react';
import { useStore } from '../store/useStore';
import KeyValueEditor from './KeyValueEditor';
import { getMethodTextColor } from './MethodBadge';
import type { HttpMethod, ContentType, KeyValueItem } from '../types';
import { HTTP_METHODS, CONTENT_TYPES, createKeyValueItem } from '../types';

// Tab type
type TabType = 'params' | 'headers' | 'body';

const RequestPanel: React.FC = () => {
  const {
    currentRequest,
    updateCurrentRequest,
    sendRequest,
    isSending,
    requestTab,
    setRequestTab,
  } = useStore();

  const [isMethodDropdownOpen, setIsMethodDropdownOpen] = useState(false);

  // Get current method color
  const methodColorClass = useMemo(
    () => getMethodTextColor(currentRequest.method),
    [currentRequest.method]
  );

  // Convert headers/params to KeyValueItem format
  const headersWithId: KeyValueItem[] = useMemo(() => {
    return currentRequest.headers.map((h, i) => ({
      id: `header_${i}`,
      key: h.key,
      value: h.value,
      enabled: h.enabled,
    }));
  }, [currentRequest.headers]);

  const paramsWithId: KeyValueItem[] = useMemo(() => {
    return currentRequest.params.map((p, i) => ({
      id: `param_${i}`,
      key: p.key,
      value: p.value,
      enabled: p.enabled,
    }));
  }, [currentRequest.params]);

  // Handle URL change
  const handleUrlChange = useCallback(
    (e: React.ChangeEvent<HTMLInputElement>) => {
      updateCurrentRequest({ url: e.target.value });
    },
    [updateCurrentRequest]
  );

  // Handle method change
  const handleMethodChange = useCallback(
    (method: HttpMethod) => {
      updateCurrentRequest({ method });
      setIsMethodDropdownOpen(false);
    },
    [updateCurrentRequest]
  );

  // Handle headers change
  const handleHeadersChange = useCallback(
    (items: KeyValueItem[]) => {
      updateCurrentRequest({
        headers: items.map((item) => ({
          key: item.key,
          value: item.value,
          enabled: item.enabled,
        })),
      });
    },
    [updateCurrentRequest]
  );

  // Handle params change
  const handleParamsChange = useCallback(
    (items: KeyValueItem[]) => {
      updateCurrentRequest({
        params: items.map((item) => ({
          key: item.key,
          value: item.value,
          enabled: item.enabled,
        })),
      });
    },
    [updateCurrentRequest]
  );

  // Handle body type change
  const handleBodyTypeChange = useCallback(
    (content_type: ContentType) => {
      updateCurrentRequest({
        body: { ...currentRequest.body, content_type },
      });
    },
    [currentRequest.body, updateCurrentRequest]
  );

  // Handle body content change
  const handleBodyContentChange = useCallback(
    (e: React.ChangeEvent<HTMLTextAreaElement>) => {
      updateCurrentRequest({
        body: { ...currentRequest.body, content: e.target.value },
      });
    },
    [currentRequest.body, updateCurrentRequest]
  );

  // Handle keyboard shortcut for sending
  const handleKeyDown = useCallback(
    (e: React.KeyboardEvent) => {
      if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
        e.preventDefault();
        sendRequest();
      }
    },
    [sendRequest]
  );

  // Count active params and headers
  const activeParamsCount = currentRequest.params.filter((p) => p.enabled && p.key).length;
  const activeHeadersCount = currentRequest.headers.filter((h) => h.enabled && h.key).length;

  // Tab configuration
  const tabs: { id: TabType; label: string; icon: React.ReactNode; count?: number }[] = [
    { id: 'params', label: 'Params', icon: <List size={14} />, count: activeParamsCount },
    { id: 'headers', label: 'Headers', icon: <Settings2 size={14} />, count: activeHeadersCount },
    { id: 'body', label: 'Body', icon: <FileCode size={14} /> },
  ];

  return (
    <div className="flex flex-col h-full bg-dark-bg" onKeyDown={handleKeyDown}>
      {/* URL Bar */}
      <div className="flex items-center gap-2 p-4 border-b border-dark-border">
        {/* Method Dropdown */}
        <div className="relative">
          <motion.button
            whileTap={{ scale: 0.98 }}
            onClick={() => setIsMethodDropdownOpen(!isMethodDropdownOpen)}
            className={`flex items-center gap-1 px-3 py-2 bg-dark-input border border-dark-border rounded-lg font-mono font-bold text-sm ${methodColorClass} hover:border-dark-400 transition-colors min-w-[100px]`}
          >
            <span>{currentRequest.method}</span>
            <ChevronDown size={14} className="text-dark-400" />
          </motion.button>

          {/* Dropdown Menu */}
          {isMethodDropdownOpen && (
            <>
              <div
                className="fixed inset-0 z-10"
                onClick={() => setIsMethodDropdownOpen(false)}
              />
              <motion.div
                initial={{ opacity: 0, y: -10 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -10 }}
                className="absolute top-full left-0 mt-1 z-20 bg-dark-panel border border-dark-border rounded-lg shadow-xl overflow-hidden min-w-[120px]"
              >
                {HTTP_METHODS.map((method) => (
                  <button
                    key={method}
                    onClick={() => handleMethodChange(method)}
                    className={`w-full px-3 py-2 text-left font-mono font-bold text-sm ${getMethodTextColor(method)} hover:bg-dark-hover transition-colors ${
                      currentRequest.method === method ? 'bg-dark-hover' : ''
                    }`}
                  >
                    {method}
                  </button>
                ))}
              </motion.div>
            </>
          )}
        </div>

        {/* URL Input */}
        <input
          type="text"
          value={currentRequest.url}
          onChange={handleUrlChange}
          placeholder="Enter request URL (e.g., https://api.example.com/users)"
          className="flex-1 px-4 py-2 bg-dark-input border border-dark-border rounded-lg text-dark-text placeholder-dark-muted font-mono text-sm focus:outline-none focus:border-accent focus:ring-1 focus:ring-accent/30 transition-all"
        />

        {/* Send Button */}
        <motion.button
          whileHover={{ scale: 1.02 }}
          whileTap={{ scale: 0.98 }}
          onClick={sendRequest}
          disabled={isSending}
          className="flex items-center gap-2 px-6 py-2 bg-accent text-white font-semibold rounded-lg hover:bg-accent-600 disabled:opacity-50 disabled:cursor-not-allowed transition-colors glow-sm"
        >
          {isSending ? (
            <>
              <motion.div
                animate={{ rotate: 360 }}
                transition={{ duration: 1, repeat: Infinity, ease: 'linear' }}
                className="w-4 h-4 border-2 border-white border-t-transparent rounded-full"
              />
              Sending...
            </>
          ) : (
            <>
              <Send size={16} />
              Send
            </>
          )}
        </motion.button>
      </div>

      {/* Tabs */}
      <div className="flex items-center gap-1 px-4 py-2 border-b border-dark-border bg-dark-panel">
        {tabs.map((tab) => (
          <button
            key={tab.id}
            onClick={() => setRequestTab(tab.id)}
            className={`flex items-center gap-2 px-3 py-1.5 text-sm font-medium rounded-md transition-colors ${
              requestTab === tab.id
                ? 'text-accent bg-accent/10'
                : 'text-dark-400 hover:text-dark-200 hover:bg-dark-hover'
            }`}
          >
            {tab.icon}
            {tab.label}
            {tab.count !== undefined && tab.count > 0 && (
              <span className="px-1.5 py-0.5 text-xs bg-dark-border text-dark-300 rounded-full">
                {tab.count}
              </span>
            )}
          </button>
        ))}
      </div>

      {/* Tab Content */}
      <div className="flex-1 overflow-hidden">
        {/* Params Tab */}
        {requestTab === 'params' && (
          <div className="h-full overflow-auto">
            <KeyValueEditor
              items={paramsWithId}
              onChange={handleParamsChange}
              keyPlaceholder="Parameter name"
              valuePlaceholder="Value"
            />
          </div>
        )}

        {/* Headers Tab */}
        {requestTab === 'headers' && (
          <div className="h-full overflow-auto">
            <KeyValueEditor
              items={headersWithId}
              onChange={handleHeadersChange}
              keyPlaceholder="Header name"
              valuePlaceholder="Value"
            />
          </div>
        )}

        {/* Body Tab */}
        {requestTab === 'body' && (
          <div className="h-full flex flex-col">
            {/* Body Type Selector */}
            <div className="flex items-center gap-2 px-4 py-2 border-b border-dark-border bg-dark-input">
              {CONTENT_TYPES.map((type) => (
                <button
                  key={type.value}
                  onClick={() => handleBodyTypeChange(type.value)}
                  className={`px-3 py-1 text-sm rounded-md transition-colors ${
                    currentRequest.body.content_type === type.value
                      ? 'text-accent bg-accent/10 font-medium'
                      : 'text-dark-400 hover:text-dark-200 hover:bg-dark-hover'
                  }`}
                >
                  {type.label}
                </button>
              ))}
            </div>

            {/* Body Content */}
            <div className="flex-1 p-4">
              {currentRequest.body.content_type === 'none' ? (
                <div className="flex items-center justify-center h-full text-dark-500 text-sm">
                  This request does not have a body
                </div>
              ) : (
                <textarea
                  value={currentRequest.body.content}
                  onChange={handleBodyContentChange}
                  placeholder={
                    currentRequest.body.content_type === 'json'
                      ? '{\n  "key": "value"\n}'
                      : 'Enter request body...'
                  }
                  className="w-full h-full p-4 bg-dark-input border border-dark-border rounded-lg text-dark-text placeholder-dark-muted font-mono text-sm resize-none focus:outline-none focus:border-accent focus:ring-1 focus:ring-accent/30 transition-all"
                />
              )}
            </div>
          </div>
        )}
      </div>

      {/* Footer with keyboard shortcut hint */}
      <div className="flex items-center justify-end px-4 py-2 border-t border-dark-border bg-dark-panel">
        <span className="text-xs text-dark-500">
          Press{' '}
          <kbd className="px-1.5 py-0.5 bg-dark-hover rounded text-dark-300">Ctrl</kbd>
          {' + '}
          <kbd className="px-1.5 py-0.5 bg-dark-hover rounded text-dark-300">Enter</kbd>
          {' '}to send
        </span>
      </div>
    </div>
  );
};

export default RequestPanel;
