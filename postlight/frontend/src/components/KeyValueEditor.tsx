/**
 * KeyValueEditor component for editing headers and query parameters.
 */

import React, { useCallback } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Plus, Trash2, GripVertical } from 'lucide-react';
import type { KeyValueItem } from '../types';

interface KeyValueEditorProps {
  items: KeyValueItem[];
  onChange: (items: KeyValueItem[]) => void;
  keyPlaceholder?: string;
  valuePlaceholder?: string;
  readOnly?: boolean;
}

const KeyValueEditor: React.FC<KeyValueEditorProps> = ({
  items,
  onChange,
  keyPlaceholder = 'Key',
  valuePlaceholder = 'Value',
  readOnly = false,
}) => {
  // Generate unique ID
  const generateId = useCallback(() => {
    return `kv_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
  }, []);

  // Add new row
  const handleAddRow = useCallback(() => {
    const newItem: KeyValueItem = {
      id: generateId(),
      key: '',
      value: '',
      enabled: true,
    };
    onChange([...items, newItem]);
  }, [items, onChange, generateId]);

  // Remove row
  const handleRemoveRow = useCallback(
    (id: string) => {
      onChange(items.filter((item) => item.id !== id));
    },
    [items, onChange]
  );

  // Toggle enabled state
  const handleToggleEnabled = useCallback(
    (id: string) => {
      onChange(
        items.map((item) =>
          item.id === id ? { ...item, enabled: !item.enabled } : item
        )
      );
    },
    [items, onChange]
  );

  // Update field value
  const handleUpdateField = useCallback(
    (id: string, field: 'key' | 'value', value: string) => {
      onChange(
        items.map((item) =>
          item.id === id ? { ...item, [field]: value } : item
        )
      );
    },
    [items, onChange]
  );

  return (
    <div className="w-full h-full flex flex-col">
      {/* Header Row */}
      <div className="flex items-center gap-2 px-2 py-2 bg-dark-panel border-b border-dark-border text-xs text-dark-400 font-medium uppercase tracking-wider">
        <div className="w-6" /> {/* Drag handle placeholder */}
        <div className="w-8 text-center">On</div>
        <div className="flex-1">Key</div>
        <div className="flex-1">Value</div>
        <div className="w-8" /> {/* Delete button placeholder */}
      </div>

      {/* Rows */}
      <div className="flex-1 overflow-auto divide-y divide-dark-border">
        <AnimatePresence mode="popLayout">
          {items.map((item) => (
            <motion.div
              key={item.id}
              initial={{ opacity: 0, height: 0 }}
              animate={{ opacity: 1, height: 'auto' }}
              exit={{ opacity: 0, height: 0 }}
              transition={{ duration: 0.15 }}
              className={`flex items-center gap-2 px-2 py-1.5 hover:bg-dark-hover transition-colors ${
                !item.enabled ? 'opacity-50' : ''
              }`}
            >
              {/* Drag Handle */}
              <div className="w-6 flex items-center justify-center cursor-grab text-dark-500 hover:text-dark-300">
                <GripVertical size={14} />
              </div>

              {/* Enable Checkbox */}
              <div className="w-8 flex items-center justify-center">
                <input
                  type="checkbox"
                  checked={item.enabled}
                  onChange={() => handleToggleEnabled(item.id)}
                  disabled={readOnly}
                  className="cursor-pointer"
                />
              </div>

              {/* Key Input */}
              <div className="flex-1">
                <input
                  type="text"
                  value={item.key}
                  onChange={(e) => handleUpdateField(item.id, 'key', e.target.value)}
                  placeholder={keyPlaceholder}
                  disabled={readOnly}
                  className="w-full px-2 py-1 text-sm bg-transparent border border-transparent hover:border-dark-border focus:border-accent focus:outline-none rounded text-dark-100 placeholder-dark-500 transition-colors"
                />
              </div>

              {/* Value Input */}
              <div className="flex-1">
                <input
                  type="text"
                  value={item.value}
                  onChange={(e) => handleUpdateField(item.id, 'value', e.target.value)}
                  placeholder={valuePlaceholder}
                  disabled={readOnly}
                  className="w-full px-2 py-1 text-sm bg-transparent border border-transparent hover:border-dark-border focus:border-accent focus:outline-none rounded text-dark-100 placeholder-dark-500 transition-colors"
                />
              </div>

              {/* Delete Button */}
              <div className="w-8 flex items-center justify-center">
                {!readOnly && (
                  <button
                    onClick={() => handleRemoveRow(item.id)}
                    className="p-1 text-dark-500 hover:text-red-500 hover:bg-dark-hover rounded transition-colors"
                    title="Remove row"
                  >
                    <Trash2 size={14} />
                  </button>
                )}
              </div>
            </motion.div>
          ))}
        </AnimatePresence>
      </div>

      {/* Add Row Button */}
      {!readOnly && (
        <motion.button
          onClick={handleAddRow}
          whileHover={{ backgroundColor: 'rgba(249, 115, 22, 0.1)' }}
          whileTap={{ scale: 0.98 }}
          className="flex items-center gap-2 w-full px-4 py-2 text-sm text-dark-300 hover:text-accent border-t border-dark-border transition-colors"
        >
          <Plus size={14} />
          <span>Add Row</span>
        </motion.button>
      )}

      {/* Empty State */}
      {items.length === 0 && (
        <div className="flex-1 flex items-center justify-center py-8 text-dark-500 text-sm">
          No items. Click "Add Row" to add one.
        </div>
      )}
    </div>
  );
};

export default KeyValueEditor;
