/**
 * SaveModal component for saving requests to collections.
 */

import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { X, Save, FolderPlus } from 'lucide-react';
import { useStore } from '../../store/useStore';
import { useCollections } from '../../hooks/useApi';
import toast from 'react-hot-toast';

interface SaveModalProps {
  isOpen: boolean;
  onClose: () => void;
}

const SaveModal: React.FC<SaveModalProps> = ({ isOpen, onClose }) => {
  const { currentRequest, collections, saveCurrentRequest } = useStore();
  const { createCollection } = useCollections();

  const [requestName, setRequestName] = useState('');
  const [selectedCollectionId, setSelectedCollectionId] = useState<string>('');
  const [isCreatingCollection, setIsCreatingCollection] = useState(false);
  const [newCollectionName, setNewCollectionName] = useState('');
  const [isSaving, setIsSaving] = useState(false);

  // Initialize with current request name
  useEffect(() => {
    if (isOpen && currentRequest) {
      setRequestName(currentRequest.name || 'New Request');
      if (collections.length > 0 && !selectedCollectionId) {
        setSelectedCollectionId(collections[0].id);
      }
    }
  }, [isOpen, currentRequest, collections, selectedCollectionId]);

  const handleSave = async () => {
    if (!requestName.trim()) {
      toast.error('Please enter a request name');
      return;
    }

    if (!selectedCollectionId) {
      toast.error('Please select a collection');
      return;
    }

    setIsSaving(true);
    try {
      await saveCurrentRequest(selectedCollectionId, requestName.trim());
      toast.success(`Saved "${requestName}"`);
      onClose();
    } catch (error) {
      toast.error('Failed to save request');
    } finally {
      setIsSaving(false);
    }
  };

  const handleCreateCollection = async () => {
    if (!newCollectionName.trim()) {
      toast.error('Please enter a collection name');
      return;
    }

    try {
      const newCollection = await createCollection(newCollectionName.trim());
      setSelectedCollectionId(newCollection.id);
      setIsCreatingCollection(false);
      setNewCollectionName('');
    } catch (error) {
      toast.error('Failed to create collection');
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      if (isCreatingCollection) {
        handleCreateCollection();
      } else {
        handleSave();
      }
    }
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
            className="modal-content w-full max-w-md mx-4"
            onClick={(e) => e.stopPropagation()}
            onKeyDown={handleKeyDown}
          >
            {/* Header */}
            <div className="flex items-center justify-between px-6 py-4 border-b border-dark-border">
              <h2 className="text-lg font-semibold text-dark-100">Save Request</h2>
              <button
                onClick={onClose}
                className="p-1 text-dark-400 hover:text-dark-200 hover:bg-dark-hover rounded transition-colors"
              >
                <X size={20} />
              </button>
            </div>

            {/* Content */}
            <div className="p-6 space-y-4">
              {/* Request Name */}
              <div>
                <label className="block text-sm font-medium text-dark-300 mb-2">
                  Request Name
                </label>
                <input
                  type="text"
                  value={requestName}
                  onChange={(e) => setRequestName(e.target.value)}
                  placeholder="Enter request name"
                  className="w-full px-3 py-2 bg-dark-input border border-dark-border rounded-lg text-dark-text placeholder-dark-muted focus:border-accent focus:ring-1 focus:ring-accent/30 transition-all"
                  autoFocus
                />
              </div>

              {/* Collection Selection */}
              <div>
                <div className="flex items-center justify-between mb-2">
                  <label className="text-sm font-medium text-dark-300">
                    Save to Collection
                  </label>
                  <button
                    onClick={() => setIsCreatingCollection(!isCreatingCollection)}
                    className="flex items-center gap-1 text-xs text-accent hover:text-accent-400 transition-colors"
                  >
                    <FolderPlus size={14} />
                    New Collection
                  </button>
                </div>

                {isCreatingCollection ? (
                  <div className="flex gap-2">
                    <input
                      type="text"
                      value={newCollectionName}
                      onChange={(e) => setNewCollectionName(e.target.value)}
                      placeholder="Collection name"
                      className="flex-1 px-3 py-2 bg-dark-input border border-dark-border rounded-lg text-dark-text placeholder-dark-muted focus:border-accent focus:ring-1 focus:ring-accent/30 transition-all"
                    />
                    <button
                      onClick={handleCreateCollection}
                      className="px-3 py-2 bg-accent text-white rounded-lg hover:bg-accent-600 transition-colors"
                    >
                      Create
                    </button>
                    <button
                      onClick={() => {
                        setIsCreatingCollection(false);
                        setNewCollectionName('');
                      }}
                      className="px-3 py-2 text-dark-300 hover:text-dark-100 hover:bg-dark-hover rounded-lg transition-colors"
                    >
                      Cancel
                    </button>
                  </div>
                ) : (
                  <select
                    value={selectedCollectionId}
                    onChange={(e) => setSelectedCollectionId(e.target.value)}
                    className="w-full px-3 py-2 bg-dark-input border border-dark-border rounded-lg text-dark-text focus:border-accent focus:ring-1 focus:ring-accent/30 transition-all"
                  >
                    {collections.length === 0 ? (
                      <option value="">No collections - create one first</option>
                    ) : (
                      collections.map((collection) => (
                        <option key={collection.id} value={collection.id}>
                          {collection.name}
                        </option>
                      ))
                    )}
                  </select>
                )}
              </div>
            </div>

            {/* Footer */}
            <div className="flex items-center justify-end gap-3 px-6 py-4 border-t border-dark-border bg-dark-bg/50">
              <button
                onClick={onClose}
                className="px-4 py-2 text-dark-300 hover:text-dark-100 hover:bg-dark-hover rounded-lg transition-colors"
              >
                Cancel
              </button>
              <button
                onClick={handleSave}
                disabled={isSaving || !selectedCollectionId || !requestName.trim()}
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
                    Save Request
                  </>
                )}
              </button>
            </div>
          </motion.div>
        </motion.div>
      )}
    </AnimatePresence>
  );
};

export default SaveModal;
