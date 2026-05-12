/**
 * Toolbar component with app controls and actions.
 */

import React, { useState, useCallback } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
  Save,
  Download,
  ChevronDown,
  Globe,
  Settings,
  Menu,
  X,
  Plus,
  Terminal,
  Code,
  FileCode,
} from 'lucide-react';
import { useStore } from '../store/useStore';
import { useEnvironments } from '../hooks/useApi';
import type { ExportFormat, Environment } from '../types';
import { EXPORT_FORMATS } from '../types';

// Export format icons
const FORMAT_ICONS: Record<ExportFormat, React.ReactNode> = {
  curl: <Terminal size={14} />,
  python: <Code size={14} />,
  javascript: <FileCode size={14} />,
  nodejs: <FileCode size={14} />,
};

const Toolbar: React.FC = () => {
  const {
    currentRequest,
    isSidebarOpen,
    toggleSidebar,
    activeEnvironment,
    environments,
    setActiveModal,
  } = useStore();

  const { activateEnvironment } = useEnvironments();

  const [isEnvDropdownOpen, setIsEnvDropdownOpen] = useState(false);
  const [isExportDropdownOpen, setIsExportDropdownOpen] = useState(false);

  // Handle environment selection
  const handleEnvironmentSelect = useCallback(
    async (env: Environment | null) => {
      await activateEnvironment(env);
      setIsEnvDropdownOpen(false);
    },
    [activateEnvironment]
  );

  // Handle export format selection
  const handleExportClick = useCallback(() => {
    setActiveModal('export');
    setIsExportDropdownOpen(false);
  }, [setActiveModal]);

  // Handle save click
  const handleSaveClick = useCallback(() => {
    setActiveModal('save');
  }, [setActiveModal]);

  // Handle environment manage click
  const handleManageEnvironments = useCallback(() => {
    setActiveModal('environment');
    setIsEnvDropdownOpen(false);
  }, [setActiveModal]);

  return (
    <div className="flex items-center justify-between h-12 px-4 bg-dark-panel border-b border-dark-border">
      {/* Left Section */}
      <div className="flex items-center gap-4">
        {/* Sidebar Toggle */}
        <motion.button
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          onClick={toggleSidebar}
          className="p-2 text-dark-400 hover:text-dark-200 hover:bg-dark-hover rounded-md transition-colors"
          title={isSidebarOpen ? 'Hide sidebar' : 'Show sidebar'}
        >
          {isSidebarOpen ? <X size={18} /> : <Menu size={18} />}
        </motion.button>

        {/* Logo / App Name */}
        <div className="flex items-center gap-2">
          <div className="w-7 h-7 bg-gradient-to-br from-accent to-accent-600 rounded-lg flex items-center justify-center">
            <span className="text-white font-bold text-sm">P</span>
          </div>
          <span className="text-dark-100 font-semibold text-lg hidden sm:block">
            Postlight
          </span>
        </div>

        {/* Request Name */}
        {currentRequest && (
          <div className="hidden md:flex items-center gap-2 text-dark-400">
            <span className="text-dark-border">/</span>
            <span className="text-sm truncate max-w-[200px]">{currentRequest.name}</span>
          </div>
        )}
      </div>

      {/* Right Section */}
      <div className="flex items-center gap-2">
        {/* Environment Selector */}
        <div className="relative">
          <motion.button
            whileTap={{ scale: 0.98 }}
            onClick={() => setIsEnvDropdownOpen(!isEnvDropdownOpen)}
            className="flex items-center gap-2 px-3 py-1.5 bg-dark-input border border-dark-border rounded-md text-sm hover:border-dark-400 transition-colors"
          >
            <Globe size={14} className="text-dark-400" />
            <span className="text-dark-200">
              {activeEnvironment?.name || 'No Environment'}
            </span>
            <ChevronDown size={14} className="text-dark-500" />
          </motion.button>

          {/* Environment Dropdown */}
          <AnimatePresence>
            {isEnvDropdownOpen && (
              <>
                <div
                  className="fixed inset-0 z-10"
                  onClick={() => setIsEnvDropdownOpen(false)}
                />
                <motion.div
                  initial={{ opacity: 0, y: -10 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -10 }}
                  className="absolute top-full right-0 mt-1 z-20 bg-dark-panel border border-dark-border rounded-lg shadow-xl overflow-hidden min-w-[200px]"
                >
                  <button
                    onClick={() => handleEnvironmentSelect(null)}
                    className={`w-full px-3 py-2 text-left text-sm hover:bg-dark-hover transition-colors flex items-center gap-2 ${
                      !activeEnvironment ? 'text-accent' : 'text-dark-300'
                    }`}
                  >
                    <span className="w-2 h-2 rounded-full bg-dark-500" />
                    No Environment
                  </button>
                  <div className="h-px bg-dark-border" />
                  {environments.map((env) => (
                    <button
                      key={env.id}
                      onClick={() => handleEnvironmentSelect(env)}
                      className={`w-full px-3 py-2 text-left text-sm hover:bg-dark-hover transition-colors flex items-center gap-2 ${
                        activeEnvironment?.id === env.id ? 'text-accent' : 'text-dark-300'
                      }`}
                    >
                      <span
                        className={`w-2 h-2 rounded-full ${
                          env.is_active ? 'bg-green-500' : 'bg-dark-500'
                        }`}
                      />
                      {env.name}
                    </button>
                  ))}
                  {environments.length === 0 && (
                    <div className="px-3 py-4 text-center text-dark-500 text-sm">
                      No environments configured
                    </div>
                  )}
                  <div className="h-px bg-dark-border" />
                  <button
                    onClick={handleManageEnvironments}
                    className="w-full px-3 py-2 text-left text-sm text-accent hover:bg-dark-hover transition-colors flex items-center gap-2"
                  >
                    <Plus size={14} />
                    Add Environment
                  </button>
                </motion.div>
              </>
            )}
          </AnimatePresence>
        </div>

        {/* Divider */}
        <div className="w-px h-6 bg-dark-border" />

        {/* Save Button */}
        <motion.button
          whileHover={{ scale: 1.02 }}
          whileTap={{ scale: 0.98 }}
          onClick={handleSaveClick}
          disabled={!currentRequest}
          className="flex items-center gap-2 px-3 py-1.5 text-sm text-dark-200 hover:text-dark-100 hover:bg-dark-hover disabled:opacity-50 disabled:cursor-not-allowed rounded-md transition-colors"
          title="Save request (Ctrl+S)"
        >
          <Save size={14} />
          <span className="hidden sm:inline">Save</span>
        </motion.button>

        {/* Export Button */}
        <motion.button
          whileHover={{ scale: 1.02 }}
          whileTap={{ scale: 0.98 }}
          onClick={handleExportClick}
          disabled={!currentRequest}
          className="flex items-center gap-2 px-3 py-1.5 text-sm text-dark-200 hover:text-dark-100 hover:bg-dark-hover disabled:opacity-50 disabled:cursor-not-allowed rounded-md transition-colors"
          title="Export request (Ctrl+E)"
        >
          <Download size={14} />
          <span className="hidden sm:inline">Export</span>
        </motion.button>

        {/* Divider */}
        <div className="w-px h-6 bg-dark-border" />

        {/* Settings */}
        <motion.button
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          className="p-2 text-dark-400 hover:text-dark-200 hover:bg-dark-hover rounded-md transition-colors"
          title="Settings"
        >
          <Settings size={16} />
        </motion.button>
      </div>
    </div>
  );
};

export default Toolbar;
