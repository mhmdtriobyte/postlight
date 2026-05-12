/**
 * EnvironmentModal component for managing environment variables.
 */

import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { X, Save, Plus, Trash2 } from 'lucide-react';
import { useStore } from '../../store/useStore';
import { useEnvironments } from '../../hooks/useApi';
import type { Environment } from '../../types';
import { createEmptyEnvironment } from '../../types';
import toast from 'react-hot-toast';

interface EnvironmentModalProps {
  isOpen: boolean;
  onClose: () => void;
  environment?: Environment | null;
}

interface VariableRow {
  id: string;
  key: string;
  value: string;
}

const EnvironmentModal: React.FC<EnvironmentModalProps> = ({
  isOpen,
  onClose,
  environment,
}) => {
  const { createEnvironment, saveEnvironment, deleteEnvironment } = useEnvironments();

  const [name, setName] = useState('');
  const [variables, setVariables] = useState<VariableRow[]>([]);
  const [isSaving, setIsSaving] = useState(false);
  const [isDeleting, setIsDeleting] = useState(false);

  const isEditing = !!environment;

  // Initialize form when modal opens
  useEffect(() => {
    if (isOpen) {
      if (environment) {
        setName(environment.name);
        const vars = Object.entries(environment.variables).map(([key, value]) => ({
          id: crypto.randomUUID(),
          key,
          value,
        }));
        setVariables(vars.length > 0 ? vars : [{ id: crypto.randomUUID(), key: '', value: '' }]);
      } else {
        setName('');
        setVariables([{ id: crypto.randomUUID(), key: '', value: '' }]);
      }
    }
  }, [isOpen, environment]);

  const handleAddVariable = () => {
    setVariables([...variables, { id: crypto.randomUUID(), key: '', value: '' }]);
  };

  const handleRemoveVariable = (id: string) => {
    if (variables.length > 1) {
      setVariables(variables.filter((v) => v.id !== id));
    }
  };

  const handleVariableChange = (id: string, field: 'key' | 'value', value: string) => {
    setVariables(
      variables.map((v) => (v.id === id ? { ...v, [field]: value } : v))
    );
  };

  const handleSave = async () => {
    if (!name.trim()) {
      toast.error('Please enter an environment name');
      return;
    }

    setIsSaving(true);
    try {
      // Convert variables array to object
      const variablesObj: Record<string, string> = {};
      variables.forEach((v) => {
        if (v.key.trim()) {
          variablesObj[v.key.trim()] = v.value;
        }
      });

      if (isEditing && environment) {
        await saveEnvironment({
          ...environment,
          name: name.trim(),
          variables: variablesObj,
        });
        toast.success('Environment saved');
      } else {
        await createEnvironment(name.trim(), variablesObj);
      }
      onClose();
    } catch (error) {
      toast.error(isEditing ? 'Failed to save environment' : 'Failed to create environment');
    } finally {
      setIsSaving(false);
    }
  };

  const handleDelete = async () => {
    if (!environment) return;

    if (!confirm(`Delete environment "${environment.name}"?`)) return;

    setIsDeleting(true);
    try {
      await deleteEnvironment(environment.id);
      onClose();
    } catch (error) {
      toast.error('Failed to delete environment');
    } finally {
      setIsDeleting(false);
    }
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
            className="modal-content w-full max-w-lg mx-4"
            onClick={(e) => e.stopPropagation()}
            onKeyDown={handleKeyDown}
          >
            {/* Header */}
            <div className="flex items-center justify-between px-6 py-4 border-b border-dark-border">
              <h2 className="text-lg font-semibold text-dark-100">
                {isEditing ? 'Edit Environment' : 'New Environment'}
              </h2>
              <button
                onClick={onClose}
                className="p-1 text-dark-400 hover:text-dark-200 hover:bg-dark-hover rounded transition-colors"
              >
                <X size={20} />
              </button>
            </div>

            {/* Content */}
            <div className="p-6 space-y-4 max-h-[60vh] overflow-y-auto">
              {/* Environment Name */}
              <div>
                <label className="block text-sm font-medium text-dark-300 mb-2">
                  Environment Name
                </label>
                <input
                  type="text"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  placeholder="e.g., Development, Production"
                  className="w-full px-3 py-2 bg-dark-input border border-dark-border rounded-lg text-dark-text placeholder-dark-muted focus:border-accent focus:ring-1 focus:ring-accent/30 transition-all"
                  autoFocus
                />
              </div>

              {/* Variables */}
              <div>
                <div className="flex items-center justify-between mb-2">
                  <label className="text-sm font-medium text-dark-300">
                    Variables
                  </label>
                  <button
                    onClick={handleAddVariable}
                    className="flex items-center gap-1 text-xs text-accent hover:text-accent-400 transition-colors"
                  >
                    <Plus size={14} />
                    Add Variable
                  </button>
                </div>

                <div className="space-y-2">
                  {/* Header */}
                  <div className="grid grid-cols-[1fr_1fr_32px] gap-2 text-xs font-medium text-dark-400 uppercase tracking-wider px-1">
                    <span>Key</span>
                    <span>Value</span>
                    <span></span>
                  </div>

                  {/* Variable Rows */}
                  {variables.map((variable) => (
                    <div
                      key={variable.id}
                      className="grid grid-cols-[1fr_1fr_32px] gap-2 items-center"
                    >
                      <input
                        type="text"
                        value={variable.key}
                        onChange={(e) =>
                          handleVariableChange(variable.id, 'key', e.target.value)
                        }
                        placeholder="VARIABLE_NAME"
                        className="px-2 py-1.5 bg-dark-input border border-dark-border rounded text-sm text-dark-text placeholder-dark-muted focus:border-accent focus:ring-1 focus:ring-accent/30 transition-all font-mono"
                      />
                      <input
                        type="text"
                        value={variable.value}
                        onChange={(e) =>
                          handleVariableChange(variable.id, 'value', e.target.value)
                        }
                        placeholder="value"
                        className="px-2 py-1.5 bg-dark-input border border-dark-border rounded text-sm text-dark-text placeholder-dark-muted focus:border-accent focus:ring-1 focus:ring-accent/30 transition-all"
                      />
                      <button
                        onClick={() => handleRemoveVariable(variable.id)}
                        disabled={variables.length <= 1}
                        className="p-1.5 text-dark-400 hover:text-red-500 hover:bg-dark-hover rounded transition-colors disabled:opacity-30 disabled:cursor-not-allowed"
                      >
                        <Trash2 size={14} />
                      </button>
                    </div>
                  ))}
                </div>

                <p className="mt-2 text-xs text-dark-500">
                  Use variables in your requests with {'{{VARIABLE_NAME}}'} syntax
                </p>
              </div>
            </div>

            {/* Footer */}
            <div className="flex items-center justify-between px-6 py-4 border-t border-dark-border bg-dark-bg/50">
              <div>
                {isEditing && (
                  <button
                    onClick={handleDelete}
                    disabled={isDeleting}
                    className="flex items-center gap-2 px-3 py-2 text-red-500 hover:text-red-400 hover:bg-red-500/10 rounded-lg transition-colors disabled:opacity-50"
                  >
                    {isDeleting ? (
                      <div className="spinner" />
                    ) : (
                      <Trash2 size={16} />
                    )}
                    Delete
                  </button>
                )}
              </div>

              <div className="flex items-center gap-3">
                <button
                  onClick={onClose}
                  className="px-4 py-2 text-dark-300 hover:text-dark-100 hover:bg-dark-hover rounded-lg transition-colors"
                >
                  Cancel
                </button>
                <button
                  onClick={handleSave}
                  disabled={isSaving || !name.trim()}
                  className="flex items-center gap-2 px-4 py-2 bg-accent text-white font-medium rounded-lg hover:bg-accent-600 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
                >
                  {isSaving ? (
                    <>
                      <div className="spinner" />
                      Saving...
                    </>
                  ) : (
                    <>
                      <Save size={16} />
                      {isEditing ? 'Save Changes' : 'Create Environment'}
                    </>
                  )}
                </button>
              </div>
            </div>
          </motion.div>
        </motion.div>
      )}
    </AnimatePresence>
  );
};

export default EnvironmentModal;
