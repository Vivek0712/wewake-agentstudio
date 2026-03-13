import React, { useMemo, useState } from 'react';
import Modal from '../ui/Modal';
import Button from '../ui/Button';

// Merge values into a configuration based on placeholder rules
function applyPlaceholderValues(publicConfig, placeholderConfig, values) {
  const conf = JSON.parse(JSON.stringify(publicConfig || {}));

  // Tools
  const toolsPC = placeholderConfig?.tools?.placeholderConfig || {};
  if (conf.tools && conf.tools.configurations && typeof conf.tools.configurations === 'object') {
    for (const [toolId, fields] of Object.entries(toolsPC)) {
      if (toolId === 'global') continue;
      const tconf = conf.tools.configurations[toolId];
      if (!tconf) continue;
      for (const [field, on] of Object.entries(fields)) {
        if (!on) continue;
        const valKey = `tools.${toolId}.${field}`;
        if (values[valKey] !== undefined) {
          tconf[field] = values[valKey];
        }
      }
    }
  }

  // MCP
  const mcpPC = placeholderConfig?.mcp?.placeholderConfig || {};
  if (conf.mcp && Array.isArray(conf.mcp.clients)) {
    conf.mcp.clients = conf.mcp.clients.map((client) => {
      const rules = mcpPC[client.id] || {};
      const patched = { ...client };
      for (const [field, on] of Object.entries(rules)) {
        if (!on) continue;
        const valKey = `mcp.${client.id}.${field}`;
        if (values[valKey] !== undefined) {
          patched[field] = values[valKey];
        }
      }
      return patched;
    });
  }

  // Memory
  const memPC = placeholderConfig?.memory?.placeholderConfig || {};
  const memGlobal = memPC.global || {};
  const memInd = memPC.individual || {};
  if (conf.memory && typeof conf.memory === 'object') {
    for (const [field, on] of Object.entries(memInd)) {
      if (!on) continue;
      const valKey = `memory.${field}`;
      if (values[valKey] !== undefined) {
        conf.memory[field] = values[valKey];
      }
    }
    // No-op for memGlobal; field-level handled above
  }

  return conf;
}

export default function PlaceholderSetupModal({ isOpen, onClose, agent, onComplete }) {
  const placeholderConfig = agent?.placeholder_config || {};
  const publicConfig = agent?.public_configuration || agent?.configuration || {};

  const fields = useMemo(() => {
    const list = [];

    // Tools
    const toolsPC = placeholderConfig?.tools?.placeholderConfig || {};
    for (const [toolId, fields] of Object.entries(toolsPC)) {
      if (toolId === 'global') continue;
      for (const [field, on] of Object.entries(fields)) {
        if (!on) continue;
        list.push({ key: `tools.${toolId}.${field}`, label: `${toolId}.${field}`, section: 'Tools' });
      }
    }

    // MCP
    const mcpPC = placeholderConfig?.mcp?.placeholderConfig || {};
    for (const [clientId, fields] of Object.entries(mcpPC)) {
      if (clientId === 'global') continue;
      for (const [field, on] of Object.entries(fields)) {
        if (!on) continue;
        list.push({ key: `mcp.${clientId}.${field}`, label: `mcp:${clientId}.${field}`, section: 'MCP' });
      }
    }

    // Memory
    const memPC = placeholderConfig?.memory?.placeholderConfig || {};
    const memInd = memPC.individual || {};
    for (const [field, on] of Object.entries(memInd)) {
      if (!on) continue;
      list.push({ key: `memory.${field}`, label: `memory.${field}`, section: 'Memory' });
    }

    return list;
  }, [placeholderConfig]);

  const [values, setValues] = useState({});

  const handleSubmit = () => {
    const privateConfig = applyPlaceholderValues(publicConfig, placeholderConfig, values);
    onComplete && onComplete({ ...agent, configuration: privateConfig, is_placeholder: false });
  };

  return (
    <Modal isOpen={isOpen} onClose={onClose} title={`Setup ${agent?.name || 'Agent'} Configuration`} size="lg">
      <div className="space-y-4">
        <div className="text-gray-300 text-sm">
          Fill in the required values so this agent can run in your workflow.
        </div>

        {fields.length === 0 ? (
          <div className="text-gray-400 text-sm">No placeholder fields detected.</div>
        ) : (
          <div className="space-y-3">
            {fields.map((f) => (
              <div key={f.key} className="grid grid-cols-3 gap-3 items-center">
                <div className="text-sm text-gray-400 col-span-1">{f.section}</div>
                <div className="text-white col-span-1">{f.label}</div>
                <input
                  className="col-span-1 w-full px-3 py-2 rounded border border-gray-600 bg-gray-800 text-white"
                  value={values[f.key] || ''}
                  onChange={(e) => setValues((s) => ({ ...s, [f.key]: e.target.value }))}
                  placeholder="Enter value"
                />
              </div>
            ))}
          </div>
        )}

        <div className="flex justify-end gap-2 pt-2">
          <Button variant="secondary" onClick={onClose}>Cancel</Button>
          <Button variant="primary" onClick={handleSubmit} disabled={fields.length === 0}>Save</Button>
        </div>
      </div>
    </Modal>
  );
}


