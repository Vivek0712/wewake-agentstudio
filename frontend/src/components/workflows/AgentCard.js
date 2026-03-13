import React from 'react';
import Button from '../ui/Button';

export default function AgentCard({ agent, index, onEdit, onRemove, onSetup }) {
  const sourceIcon = agent?.source === 'marketplace' ? '🏪' : agent?.source === 'library' ? '📚' : '🆕';
  const isPlaceholder = !!agent?.is_placeholder;

  return (
    <div className="flex items-start justify-between p-3 border border-gray-700 rounded-lg bg-gray-800">
      <div className="flex items-start gap-3">
        <div className="text-xl select-none" title={agent?.source || 'new'}>{sourceIcon}</div>
        <div>
          <div className="text-white font-medium">
            {agent?.name || `Agent ${index + 1}`}
          </div>
          <div className="text-sm text-gray-400">
            {agent?.description || 'No description'}
          </div>
          {isPlaceholder && (
            <div className="mt-1 text-xs inline-flex items-center gap-1 px-2 py-0.5 rounded bg-yellow-900/30 text-yellow-300 border border-yellow-700">
              ⚠️ Needs configuration
            </div>
          )}
        </div>
      </div>
      <div className="flex items-center gap-2">
        {isPlaceholder && (
          <Button size="sm" variant="primary" onClick={onSetup}>Setup</Button>
        )}
        <Button size="sm" variant="secondary" onClick={onEdit}>Edit</Button>
        <Button size="sm" variant="ghost" onClick={onRemove}>Remove</Button>
      </div>
    </div>
  );
}


