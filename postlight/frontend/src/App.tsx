/**
 * Main App component for Postlight API Tester.
 */

import React, { useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import Sidebar from './components/Sidebar';
import Toolbar from './components/Toolbar';
import RequestPanel from './components/RequestPanel';
import ResponsePanel from './components/ResponsePanel';
import SaveModal from './components/modals/SaveModal';
import ExportModal from './components/modals/ExportModal';
import EnvironmentModal from './components/modals/EnvironmentModal';
import { useStore } from './store/useStore';
import { useKeyboardShortcuts } from './hooks/useApi';

const App: React.FC = () => {
  // Get state and actions from store
  const {
    isSidebarOpen,
    activeModal,
    setActiveModal,
    loadInitialData,
    isLoading,
    activeEnvironment,
  } = useStore();

  // Enable keyboard shortcuts
  useKeyboardShortcuts();

  // Load initial data on mount
  useEffect(() => {
    loadInitialData();
  }, [loadInitialData]);

  return (
    <div className="h-screen flex flex-col bg-dark-bg text-dark-text overflow-hidden">
      {/* Toolbar */}
      <Toolbar />

      {/* Main Content - 3 column layout */}
      <div className="flex-1 flex overflow-hidden">
        {/* Sidebar */}
        <AnimatePresence mode="wait">
          {isSidebarOpen && (
            <motion.div
              initial={{ width: 0, opacity: 0 }}
              animate={{ width: 280, opacity: 1 }}
              exit={{ width: 0, opacity: 0 }}
              transition={{ duration: 0.2, ease: 'easeOut' }}
              className="flex-shrink-0 overflow-hidden border-r border-dark-border"
            >
              <Sidebar />
            </motion.div>
          )}
        </AnimatePresence>

        {/* Request Panel */}
        <div className="flex-1 flex flex-col min-w-0 border-r border-dark-border">
          <RequestPanel />
        </div>

        {/* Response Panel */}
        <motion.div
          initial={{ width: '35%' }}
          animate={{ width: '40%' }}
          className="flex-shrink-0 min-w-[300px] max-w-[50%]"
        >
          <ResponsePanel />
        </motion.div>
      </div>

      {/* Status Bar */}
      <div className="h-6 px-4 flex items-center justify-between bg-dark-panel border-t border-dark-border text-xs text-dark-muted">
        <div className="flex items-center gap-4">
          <span className="text-dark-400">Postlight API Tester</span>
          {activeEnvironment && (
            <span className="flex items-center gap-1.5">
              <span className="w-1.5 h-1.5 rounded-full bg-green-500" />
              <span className="text-dark-300">{activeEnvironment.name}</span>
            </span>
          )}
        </div>
        <div className="flex items-center gap-4">
          <span className="text-dark-500">
            <kbd className="px-1 py-0.5 bg-dark-hover rounded text-dark-400 text-[10px]">Ctrl</kbd>
            +
            <kbd className="px-1 py-0.5 bg-dark-hover rounded text-dark-400 text-[10px]">Enter</kbd>
            {' '}to send
          </span>
          <span className="text-dark-500">v1.0.0</span>
        </div>
      </div>

      {/* Modals */}
      <SaveModal
        isOpen={activeModal === 'save'}
        onClose={() => setActiveModal(null)}
      />
      <ExportModal
        isOpen={activeModal === 'export'}
        onClose={() => setActiveModal(null)}
      />
      <EnvironmentModal
        isOpen={activeModal === 'environment'}
        onClose={() => setActiveModal(null)}
      />

      {/* Loading Overlay */}
      <AnimatePresence>
        {isLoading && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 bg-dark-bg/80 backdrop-blur-sm flex items-center justify-center z-50"
          >
            <div className="flex flex-col items-center gap-4">
              <div className="w-12 h-12 border-3 border-accent border-t-transparent rounded-full animate-spin" />
              <p className="text-dark-300 text-sm">Loading...</p>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
};

export default App;
