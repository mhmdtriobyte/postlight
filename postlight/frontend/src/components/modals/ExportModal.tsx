/**
 * ExportModal component for exporting requests to various code formats.
 */

import React, { useState, useEffect, useCallback } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { X, Copy, Check, Download, Terminal, Code, FileCode } from 'lucide-react';
import { useStore } from '../../store/useStore';
import { useClipboard } from '../../hooks/useApi';
import type { ExportFormat } from '../../types';
import { EXPORT_FORMATS } from '../../types';

interface ExportModalProps {
  isOpen: boolean;
  onClose: () => void;
}

const FORMAT_ICONS: Record<ExportFormat, React.ReactNode> = {
  curl: <Terminal size={16} />,
  python: <Code size={16} />,
  javascript: <FileCode size={16} />,
  nodejs: <FileCode size={16} />,
};

const ExportModal: React.FC<ExportModalProps> = ({ isOpen, onClose }) => {
  const { exportCurrentRequest, currentRequest } = useStore();
  const { copyToClipboard } = useClipboard();

  const [selectedFormat, setSelectedFormat] = useState<ExportFormat>('curl');
  const [exportedCode, setExportedCode] = useState<string>('');
  const [isLoading, setIsLoading] = useState(false);
  const [copied, setCopied] = useState(false);

  // Generate export code when format changes
  const generateExport = useCallback(async () => {
    if (!isOpen || !currentRequest.url) return;

    setIsLoading(true);
    try {
      const code = await exportCurrentRequest(selectedFormat);
      setExportedCode(code);
    } catch (error) {
      setExportedCode(`// Error generating ${selectedFormat} code\n// ${error}`);
    } finally {
      setIsLoading(false);
    }
  }, [isOpen, selectedFormat, exportCurrentRequest, currentRequest.url]);

  useEffect(() => {
    generateExport();
  }, [generateExport]);

  const handleCopy = async () => {
    const success = await copyToClipboard(exportedCode, `${selectedFormat.toUpperCase()} code copied!`);
    if (success) {
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  };

  const handleDownload = () => {
    const extensions: Record<ExportFormat, string> = {
      curl: 'sh',
      python: 'py',
      javascript: 'js',
      nodejs: 'js',
    };

    const blob = new Blob([exportedCode], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `request.${extensions[selectedFormat]}`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Escape') {
      onClose();
    }
  };

  return (
    <AnimatePresence>
      {isOpen && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          className="modal-overlay"
          onClick={onClose}
        >
          <motion.div
            initial={{ opacity: 0, scale: 0.95, y: 20 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
            exit={{ opacity: 0, scale: 0.95, y: 20 }}
            transition={{ duration: 0.15 }}
            className="modal-content w-full max-w-2xl mx-4"
            onClick={(e) => e.stopPropagation()}
            onKeyDown={handleKeyDown}
          >
            {/* Header */}
            <div className="flex items-center justify-between px-6 py-4 border-b border-dark-border">
              <h2 className="text-lg font-semibold text-dark-100">Export Request</h2>
              <button
                onClick={onClose}
                className="p-1 text-dark-400 hover:text-dark-200 hover:bg-dark-hover rounded transition-colors"
              >
                <X size={20} />
              </button>
            </div>

            {/* Content */}
            <div className="p-6">
              {/* Format Selection */}
              <div className="mb-4">
                <label className="block text-sm font-medium text-dark-300 mb-2">
                  Export Format
                </label>
                <div className="flex flex-wrap gap-2">
                  {EXPORT_FORMATS.map((format) => (
                    <button
                      key={format.value}
                      onClick={() => setSelectedFormat(format.value)}
                      className={`flex items-center gap-2 px-3 py-2 rounded-lg text-sm font-medium transition-colors ${
                        selectedFormat === format.value
                          ? 'bg-accent text-white'
                          : 'bg-dark-panel text-dark-300 hover:text-dark-100 hover:bg-dark-hover border border-dark-border'
                      }`}
                    >
                      {FORMAT_ICONS[format.value]}
                      {format.label}
                    </button>
                  ))}
                </div>
              </div>

              {/* Code Preview */}
              <div className="mb-4">
                <div className="flex items-center justify-between mb-2">
                  <label className="text-sm font-medium text-dark-300">
                    Generated Code
                  </label>
                  <div className="flex items-center gap-2">
                    <button
                      onClick={handleCopy}
                      disabled={isLoading || !exportedCode}
                      className="flex items-center gap-1.5 px-3 py-1.5 text-sm text-dark-300 hover:text-dark-100 hover:bg-dark-hover rounded transition-colors disabled:opacity-50"
                    >
                      {copied ? (
                        <>
                          <Check size={14} className="text-green-500" />
                          Copied
                        </>
                      ) : (
                        <>
                          <Copy size={14} />
                          Copy
                        </>
                      )}
                    </button>
                    <button
                      onClick={handleDownload}
                      disabled={isLoading || !exportedCode}
                      className="flex items-center gap-1.5 px-3 py-1.5 text-sm text-dark-300 hover:text-dark-100 hover:bg-dark-hover rounded transition-colors disabled:opacity-50"
                    >
                      <Download size={14} />
                      Download
                    </button>
                  </div>
                </div>

                <div className="relative bg-dark-input border border-dark-border rounded-lg overflow-hidden">
                  {isLoading ? (
                    <div className="flex items-center justify-center h-64">
                      <div className="spinner" />
                    </div>
                  ) : (
                    <pre className="p-4 text-sm font-mono text-dark-100 overflow-x-auto max-h-80">
                      <code>{exportedCode || '// No request to export'}</code>
                    </pre>
                  )}
                </div>
              </div>
            </div>

            {/* Footer */}
            <div className="flex items-center justify-end gap-3 px-6 py-4 border-t border-dark-border bg-dark-bg/50">
              <button
                onClick={onClose}
                className="px-4 py-2 text-dark-300 hover:text-dark-100 hover:bg-dark-hover rounded-lg transition-colors"
              >
                Close
              </button>
            </div>
          </motion.div>
        </motion.div>
      )}
    </AnimatePresence>
  );
};

export default ExportModal;
