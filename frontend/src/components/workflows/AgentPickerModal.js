import React, { useEffect, useState } from 'react';
import Modal from '../ui/Modal';
import Button from '../ui/Button';
import libraryApi from '../../services/api/libraryApi';
import marketplaceApi from '../../services/api/marketplaceApi';

export default function AgentPickerModal({ isOpen, onClose, source = 'library', onSelect }) {
  const [items, setItems] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');
  const isLibrary = source === 'library';

  useEffect(() => {
    if (!isOpen) return;
    let cancelled = false;
    const load = async () => {
      setIsLoading(true);
      setError('');
      try {
        if (isLibrary) {
          const resp = await libraryApi.listLibraryItems('agent');
          if (!cancelled) {
            setItems(resp?.items || []);
          }
        } else {
          const resp = await marketplaceApi.listAgentsPublic();
          if (!cancelled) {
            setItems(resp?.items || resp?.data || []);
          }
        }
      } catch (e) {
        if (!cancelled) setError(e.message || 'Failed to load agents');
      } finally {
        if (!cancelled) setIsLoading(false);
      }
    };
    load();
    return () => { cancelled = true; };
  }, [isOpen, isLibrary]);

  return (
    <Modal isOpen={isOpen} onClose={onClose} size="lg" title={isLibrary ? 'Clone from Library' : 'Clone from Marketplace'}>
      <div className="space-y-4">
        {isLoading ? (
          <div className="text-gray-400">Loading…</div>
        ) : error ? (
          <div className="text-red-400 text-sm">{error}</div>
        ) : items.length === 0 ? (
          <div className="text-gray-400 text-sm">No agents found.</div>
        ) : (
          <ul className="divide-y divide-gray-700">
            {items.map((item) => (
              <li key={item.id || item.item_id} className="py-3 flex items-center justify-between">
                <div>
                  <div className="text-white font-medium">{item.name || item.title || 'Agent'}</div>
                  <div className="text-gray-400 text-xs line-clamp-2">{item.description || item.summary || '—'}</div>
                </div>
                <Button size="small" onClick={() => onSelect && onSelect(item)}>Clone</Button>
              </li>
            ))}
          </ul>
        )}
      </div>
    </Modal>
  );
}


