/**
 * ResponsePanel component for displaying HTTP response data.
 */

import React, { useState, useMemo, useCallback } from 'react';
import { motion } from 'framer-motion';
import {
  Clock,
  Download,
  Copy,
  Check,
  FileText,
  Settings2,
  Info,
  AlertCircle,
  WrapText,
} from 'lucide-react';
import { useStore } from '../store/useStore';
import { useClipboard } from '../hooks/useApi';

// Tab types
type TabType = 'body' | 'headers' | 'info';

/**
 * Get status color class based on status code.
 */
const getStatusColorClass = (status: number): string => {
  if (status >= 200 && status < 300) return 'status-badge-success';
  if (status >= 300 && status < 400) return 'status-badge-redirect';
  if (status >= 400 && status < 500) return 'status-badge-client-error';
  if (status >= 500) return 'status-badge-server-error';
  return 'status-badge-error';
};

/**
 * Format bytes to human readable.
 */
const formatBytes = (bytes: number): string => {
  if (bytes === 0) return '0 B';
  const k = 1024;
  const sizes = ['B', 'KB', 'MB', 'GB'];
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
};

/**
 * Format time in milliseconds.
 */
const formatTime = (ms: number): string => {
  if (ms < 1000) return `${ms} ms`;
  return `${(ms / 1000).toFixed(2)} s`;
};

/**
 * Syntax highlight JSON string.
 */
const highlightJson = (json: string): React.ReactNode => {
  try {
    // Parse and re-stringify to ensure proper formatting
    const parsed = JSON.parse(json);
    const formatted = JSON.stringify(parsed, null, 2);

    // Split into lines and highlight
    return formatted.split('\n').map((line, i) => {
      // Highlight different parts
      const highlightedLine = line
        // Match keys (quoted strings followed by :)
        .replace(/"([^"]+)":/g, '<span class="json-key">"$1"</span>:')
        // Match string values (quoted strings not followed by :)
        .replace(/: "([^"]*)"/g, ': <span class="json-string">"$1"</span>')
        // Match numbers
        .replace(/: (\d+\.?\d*)/g, ': <span class="json-number">$1</span>')
        // Match booleans
        .replace(/: (true|false)/g, ': <span class="json-boolean">$1</span>')
        // Match null
        .replace(/: (null)/g, ': <span class="json-null">$1</span>')
        // Match brackets
        .replace(/([{}\[\]])/g, '<span class="json-bracket">$1</span>');

      return (
        <div key={i} className="flex">
          <span className="line-number">{i + 1}</span>
          <span dangerouslySetInnerHTML={{ __html: highlightedLine }} />
        </div>
      );
    });
  } catch {
    // If not valid JSON, return plain text with line numbers
    return json.split('\n').map((line, i) => (
      <div key={i} className="flex">
        <span className="line-number">{i + 1}</span>
        <span>{line}</span>
      </div>
    ));
  }
};

const ResponsePanel: React.FC = () => {
  const { currentResponse, isSending, responseTab, setResponseTab } = useStore();
  const { copyToClipboard } = useClipboard();

  const [isPretty, setIsPretty] = useState(true);
  const [wordWrap, setWordWrap] = useState(true);
  const [copied, setCopied] = useState(false);

  // Format body
  const formattedBody = useMemo(() => {
    if (!currentResponse?.body) return '';

    if (isPretty) {
      try {
        const parsed = JSON.parse(currentResponse.body);
        return JSON.stringify(parsed, null, 2);
      } catch {
        return currentResponse.body;
      }
    }

    return currentResponse.body;
  }, [currentResponse?.body, isPretty]);

  // Check if content is JSON
  const isJson = useMemo(() => {
    if (!currentResponse?.body) return false;
    try {
      JSON.parse(currentResponse.body);
      return true;
    } catch {
      return false;
    }
  }, [currentResponse?.body]);

  // Copy to clipboard
  const handleCopy = useCallback(async () => {
    if (!formattedBody) return;
    const success = await copyToClipboard(formattedBody);
    if (success) {
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  }, [formattedBody, copyToClipboard]);

  // Download response
  const handleDownload = useCallback(() => {
    if (!currentResponse?.body) return;

    const blob = new Blob([currentResponse.body], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `response.${isJson ? 'json' : 'txt'}`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  }, [currentResponse?.body, isJson]);

  // Tab configuration
  const tabs: { id: TabType; label: string; icon: React.ReactNode }[] = [
    { id: 'body', label: 'Body', icon: <FileText size={14} /> },
    { id: 'headers', label: 'Headers', icon: <Settings2 size={14} /> },
    { id: 'info', label: 'Info', icon: <Info size={14} /> },
  ];

  // Headers count
  const headersCount = currentResponse ? Object.keys(currentResponse.headers).length : 0;

  return (
    <div className="flex flex-col h-full bg-dark-bg">
      {/* Header with Status */}
      <div className="flex items-center justify-between px-4 py-3 border-b border-dark-border">
        <div className="flex items-center gap-4">
          <h3 className="text-sm font-semibold text-dark-100">Response</h3>

          {/* Status Badge */}
          {currentResponse && (
            <motion.div
              initial={{ opacity: 0, scale: 0.9 }}
              animate={{ opacity: 1, scale: 1 }}
              className="flex items-center gap-3"
            >
              <span
                className={`px-2.5 py-1 rounded-md font-mono font-bold text-sm ${getStatusColorClass(
                  currentResponse.status_code
                )}`}
              >
                {currentResponse.status_code} {currentResponse.status_text}
              </span>

              <div className="flex items-center gap-1 text-dark-400 text-sm">
                <Clock size={14} />
                <span>{formatTime(currentResponse.elapsed_ms)}</span>
              </div>

              <span className="text-dark-400 text-sm">
                {formatBytes(currentResponse.size_bytes)}
              </span>
            </motion.div>
          )}
        </div>

        {/* Actions */}
        {currentResponse && (
          <div className="flex items-center gap-1">
            <motion.button
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
              onClick={handleCopy}
              className="p-2 text-dark-400 hover:text-dark-200 hover:bg-dark-hover rounded-md transition-colors"
              title="Copy response"
            >
              {copied ? <Check size={16} className="text-green-500" /> : <Copy size={16} />}
            </motion.button>

            <motion.button
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
              onClick={handleDownload}
              className="p-2 text-dark-400 hover:text-dark-200 hover:bg-dark-hover rounded-md transition-colors"
              title="Download response"
            >
              <Download size={16} />
            </motion.button>
          </div>
        )}
      </div>

      {/* Loading State */}
      {isSending && (
        <div className="flex-1 flex items-center justify-center">
          <div className="flex flex-col items-center gap-4">
            <motion.div
              animate={{ rotate: 360 }}
              transition={{ duration: 1, repeat: Infinity, ease: 'linear' }}
              className="w-10 h-10 border-3 border-accent border-t-transparent rounded-full"
            />
            <p className="text-dark-400 text-sm">Sending request...</p>
          </div>
        </div>
      )}

      {/* Empty State */}
      {!isSending && !currentResponse && (
        <div className="flex-1 flex items-center justify-center">
          <div className="text-center">
            <div className="w-16 h-16 mx-auto mb-4 bg-dark-panel rounded-full flex items-center justify-center">
              <AlertCircle size={28} className="text-dark-500" />
            </div>
            <p className="text-dark-300 font-medium mb-1">No response yet</p>
            <p className="text-dark-500 text-sm">Send a request to see the response here</p>
          </div>
        </div>
      )}

      {/* Response Content */}
      {!isSending && currentResponse && (
        <>
          {/* Tabs */}
          <div className="flex items-center justify-between px-4 py-2 border-b border-dark-border bg-dark-panel">
            <div className="flex items-center gap-1">
              {tabs.map((tab) => (
                <button
                  key={tab.id}
                  onClick={() => setResponseTab(tab.id)}
                  className={`flex items-center gap-2 px-3 py-1.5 text-sm font-medium rounded-md transition-colors ${
                    responseTab === tab.id
                      ? 'text-accent bg-accent/10'
                      : 'text-dark-400 hover:text-dark-200 hover:bg-dark-hover'
                  }`}
                >
                  {tab.icon}
                  {tab.label}
                  {tab.id === 'headers' && headersCount > 0 && (
                    <span className="px-1.5 py-0.5 text-xs bg-dark-border text-dark-300 rounded-full">
                      {headersCount}
                    </span>
                  )}
                </button>
              ))}
            </div>

            {/* Body Controls */}
            {responseTab === 'body' && (
              <div className="flex items-center gap-1">
                <button
                  onClick={() => setIsPretty(true)}
                  className={`px-2 py-1 text-xs rounded transition-colors ${
                    isPretty
                      ? 'text-accent bg-accent/10'
                      : 'text-dark-400 hover:text-dark-200 hover:bg-dark-hover'
                  }`}
                >
                  Pretty
                </button>
                <button
                  onClick={() => setIsPretty(false)}
                  className={`px-2 py-1 text-xs rounded transition-colors ${
                    !isPretty
                      ? 'text-accent bg-accent/10'
                      : 'text-dark-400 hover:text-dark-200 hover:bg-dark-hover'
                  }`}
                >
                  Raw
                </button>
                <div className="w-px h-4 bg-dark-border mx-1" />
                <button
                  onClick={() => setWordWrap(!wordWrap)}
                  className={`p-1 rounded transition-colors ${
                    wordWrap
                      ? 'text-accent bg-accent/10'
                      : 'text-dark-400 hover:text-dark-200 hover:bg-dark-hover'
                  }`}
                  title="Word wrap"
                >
                  <WrapText size={14} />
                </button>
              </div>
            )}
          </div>

          {/* Tab Content */}
          <div className="flex-1 overflow-hidden">
            {/* Body Tab */}
            {responseTab === 'body' && (
              <div className="h-full overflow-auto p-4">
                <pre
                  className={`font-mono text-sm text-dark-100 ${
                    wordWrap ? 'whitespace-pre-wrap break-words' : 'whitespace-pre'
                  }`}
                >
                  <code>
                    {isPretty && isJson ? highlightJson(currentResponse.body) : formattedBody}
                  </code>
                </pre>
              </div>
            )}

            {/* Headers Tab */}
            {responseTab === 'headers' && (
              <div className="h-full overflow-auto">
                <table className="w-full text-sm">
                  <thead>
                    <tr className="border-b border-dark-border bg-dark-panel">
                      <th className="table-header">Name</th>
                      <th className="table-header">Value</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-dark-border">
                    {Object.entries(currentResponse.headers).map(([key, value]) => (
                      <tr key={key} className="table-row">
                        <td className="px-4 py-2 font-mono text-accent">{key}</td>
                        <td className="px-4 py-2 font-mono text-dark-200 break-all">{value}</td>
                      </tr>
                    ))}
                    {Object.keys(currentResponse.headers).length === 0 && (
                      <tr>
                        <td colSpan={2} className="px-4 py-8 text-center text-dark-500">
                          No headers in response
                        </td>
                      </tr>
                    )}
                  </tbody>
                </table>
              </div>
            )}

            {/* Info Tab */}
            {responseTab === 'info' && (
              <div className="p-4 space-y-4">
                <div className="grid grid-cols-2 gap-4">
                  <div className="p-4 bg-dark-panel rounded-lg">
                    <p className="text-xs text-dark-500 uppercase tracking-wider mb-1">Status</p>
                    <p
                      className={`text-lg font-mono font-bold ${
                        currentResponse.status_code >= 200 && currentResponse.status_code < 300
                          ? 'text-green-500'
                          : currentResponse.status_code >= 400
                          ? 'text-red-500'
                          : 'text-blue-500'
                      }`}
                    >
                      {currentResponse.status_code} {currentResponse.status_text}
                    </p>
                  </div>

                  <div className="p-4 bg-dark-panel rounded-lg">
                    <p className="text-xs text-dark-500 uppercase tracking-wider mb-1">Time</p>
                    <p className="text-lg font-mono font-bold text-dark-100">
                      {formatTime(currentResponse.elapsed_ms)}
                    </p>
                  </div>

                  <div className="p-4 bg-dark-panel rounded-lg">
                    <p className="text-xs text-dark-500 uppercase tracking-wider mb-1">Size</p>
                    <p className="text-lg font-mono font-bold text-dark-100">
                      {formatBytes(currentResponse.size_bytes)}
                    </p>
                  </div>

                  <div className="p-4 bg-dark-panel rounded-lg">
                    <p className="text-xs text-dark-500 uppercase tracking-wider mb-1">Headers</p>
                    <p className="text-lg font-mono font-bold text-dark-100">
                      {Object.keys(currentResponse.headers).length}
                    </p>
                  </div>
                </div>

                <div className="p-4 bg-dark-panel rounded-lg">
                  <p className="text-xs text-dark-500 uppercase tracking-wider mb-2">Timestamp</p>
                  <p className="font-mono text-dark-100">
                    {new Date(currentResponse.timestamp).toLocaleString()}
                  </p>
                </div>
              </div>
            )}
          </div>
        </>
      )}
    </div>
  );
};

export default ResponsePanel;
