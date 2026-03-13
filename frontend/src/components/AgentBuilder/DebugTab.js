import React, { useState, useEffect, useCallback } from 'react';
import { CodeEditor } from '../ui';
import JSZip from 'jszip';
import { buildProject } from '../../utils/projectGenerator';

const DebugTab = ({ agentData, currentStep, generateProjectStructure, externalOpenReview = false, onCloseReview }) => {
  const [activeTab, setActiveTab] = useState('config');
  const [generatedCode, setGeneratedCode] = useState({});
  const [isReviewOpen, setIsReviewOpen] = useState(false);
  // Allow external control to open the review overlay (fullscreen)
  useEffect(() => {
    if (externalOpenReview) {
      setIsReviewOpen(true);
    }
  }, [externalOpenReview]);
  const [isConfigOpen, setIsConfigOpen] = useState(false);
  const [expandedDirs, setExpandedDirs] = useState(new Set(['agents', 'tools', 'utils', 'root']));
  
  // Derived MCP status for UI
  const enabledMcpClientsCount = (agentData?.mcp?.clients || []).filter(c => c && c.enabled).length;
  const isMcpActive = enabledMcpClientsCount > 0 || Boolean(agentData?.mcp?.enabled);

  // Use shared project generator for consistency
  const generateLocalProjectStructure = useCallback(() => {
    try {
      return buildProject(agentData);
    } catch (error) {
      console.error('Error generating project structure:', error);
      return {};
    }
  }, [agentData]);

  const getCurrentConfig = useCallback(() => {
    // Use the local generateProjectStructure function
    return generateLocalProjectStructure();
  }, [generateLocalProjectStructure]);

  useEffect(() => {
    const generateDebugCode = () => {
      try {
        const projectStructure = getCurrentConfig();
        const code = {
          'config': JSON.stringify(projectStructure, null, 2),
          ...projectStructure
        };
        setGeneratedCode(code);
        const agentFileName = (agentData?.name || 'MyAgent').toLowerCase().replace(/\s+/g, '_');
        const agentFilePath = `agents/${agentFileName}.py`;
        const defaultFile = code[agentFilePath] ? agentFilePath : Object.keys(code).find(k => k !== 'config') || 'config';
        setActiveTab(defaultFile);
      } catch (error) {
        console.error('Error generating debug code:', error);
        setGeneratedCode({ 
          'config': JSON.stringify(getCurrentConfig(), null, 2)
        });
      }
    };

    generateDebugCode();
  }, [getCurrentConfig]);

  // Manual refresh for code preview
  const refreshDebug = useCallback(() => {
    try {
      const projectStructure = getCurrentConfig();
        const code = {
        'config': JSON.stringify(projectStructure, null, 2),
        ...projectStructure
        };
        setGeneratedCode(code);
    } catch (error) {
      console.error('Error refreshing debug code:', error);
    }
  }, [getCurrentConfig]);

  const handleDownloadZip = useCallback(async () => {
    try {
      const project = getCurrentConfig();
      const zip = new JSZip();
      Object.entries(project).forEach(([path, content]) => {
        zip.file(path, typeof content === 'string' ? content : String(content));
      });
      const blob = await zip.generateAsync({ type: 'blob' });
      const a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      const baseName = (agentData?.name || 'agent').toLowerCase().replace(/\s+/g, '_');
      a.download = `${baseName}_project.zip`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      setTimeout(() => URL.revokeObjectURL(a.href), 3000);
    } catch (error) {
      console.error('Error generating zip:', error);
    }
  }, [getCurrentConfig, agentData]);

  const agentFileName = (agentData?.name || 'MyAgent').toLowerCase().replace(/\s+/g, '_');
  const files = [
    { id: 'config', name: 'Current Config', language: 'json' },
    { id: 'main.py', name: 'main.py', language: 'python' },
    { id: `agents/${agentFileName}.py`, name: `agents/${agentFileName}.py`, language: 'python' },
    { id: 'tools/tools.py', name: 'tools/tools.py', language: 'python' },
    { id: 'requirements.txt', name: 'requirements.txt', language: 'text' },
    { id: '.env', name: '.env', language: 'properties' },
    { id: 'iam.json', name: 'iam.json', language: 'json' }
  ];

  // Build a simple directory tree from generatedCode keys
  const getLanguageFor = (path) => (files.find(f => f.id === path)?.language || 'python');
  const filePaths = Object.keys(generatedCode).filter(k => k !== 'config');
  const grouped = filePaths.reduce((acc, path) => {
    const parts = path.split('/');
    const top = parts.length > 1 ? parts[0] : 'root';
    (acc[top] = acc[top] || []).push(path);
    return acc;
  }, {});

  const toggleDir = (dir) => {
    setExpandedDirs(prev => {
      const next = new Set(prev);
      if (next.has(dir)) next.delete(dir); else next.add(dir);
      return next;
    });
  };

  const Breadcrumbs = ({ path }) => {
    if (!path) return null;
    const parts = path.split('/');
    return (
      <div className="text-xs text-gray-300 flex items-center gap-1">
        {parts.map((p, i) => (
          <span key={i} className="flex items-center gap-1">
            {i > 0 && <span className="text-gray-500">/</span>}
            <span className={i === parts.length - 1 ? 'text-white' : 'text-gray-400'}>{p}</span>
          </span>
        ))}
      </div>
    );
  };

  return (
    <div className="h-full flex flex-col">
      <div className="p-3 border-b border-gray-700 flex items-center justify-end gap-2">
        <button
          onClick={handleDownloadZip}
          className={`px-3 py-1 text-white text-xs font-medium rounded transition-colors bg-gray-700 hover:bg-gray-600`}
          title="Download generated code as ZIP"
        >
          ⬇️ Download Code
        </button>
        <button
          onClick={() => { refreshDebug(); setIsConfigOpen(true); setActiveTab('config'); }}
          className={`px-3 py-1 text-white text-xs font-medium rounded transition-colors bg-gray-700 hover:bg-gray-600`}
          title="Review current configuration"
        >
          🧩 Review Config
        </button>
        <button
          onClick={() => { refreshDebug(); setIsReviewOpen(true); }}
          className={`px-3 py-1 text-white text-xs font-medium rounded transition-colors bg-blue-600 hover:bg-blue-700`}
          title="Review generated code"
        >
          👁️ Review Code
        </button>
      </div>

      {isConfigOpen && (
        <div style={{ position: 'fixed', inset: 0, background: 'rgba(17,24,39,0.85)', zIndex: 60, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
          <div style={{ width: '86%', height: '86%', background: '#0B1220', border: '1px solid #374151', borderRadius: 8, display: 'flex', flexDirection: 'column', boxShadow: '0 10px 30px rgba(0,0,0,0.5)' }}>
            <div className="p-3 border-b border-gray-700 flex items-center justify-between gap-3">
              <div className="text-xs text-gray-300">Current Config</div>
              <button className="text-xs bg-blue-600 px-2 py-1 rounded" onClick={() => setIsConfigOpen(false)}>Close</button>
            </div>
            <div style={{ flex: 1, overflow: 'hidden', padding: 12 }}>
              <CodeEditor
                value={generatedCode['config'] || '// Loading...'}
                onChange={() => {}}
                language={'json'}
                readOnly={true}
                style={{ height: '100%', fontSize: '13px', fontFamily: 'monospace' }}
              />
            </div>
          </div>
        </div>
      )}

      {isReviewOpen && (
        <div style={{ position: 'fixed', inset: 0, background: 'rgba(17,24,39,0.85)', zIndex: 60, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
          <div style={{ width: '94%', height: '92%', background: '#0B1220', border: '1px solid #374151', borderRadius: 8, display: 'flex', flexDirection: 'column', boxShadow: '0 10px 30px rgba(0,0,0,0.5)', transition: 'transform 200ms ease, opacity 200ms ease' }}>
            <div className="p-3 border-b border-gray-700 flex items-center justify-between gap-3">
              <div className="flex items-center gap-3">
                <Breadcrumbs path={activeTab} />
                <select
                  className="text-xs bg-gray-800 text-gray-200 border border-gray-700 rounded px-2 py-1"
                  value={activeTab}
                  onChange={(e) => setActiveTab(e.target.value)}
                >
                  {filePaths.sort().map(p => (
                    <option key={p} value={p}>{p}</option>
                  ))}
                </select>
              </div>
              <button className="text-xs bg-blue-600 px-2 py-1 rounded" onClick={() => { setIsReviewOpen(false); if (onCloseReview) onCloseReview(); }}>Close</button>
            </div>
            <div style={{ flex: 1, overflow: 'auto', padding: 12 }}>
              <CodeEditor
                value={generatedCode[activeTab] || '// Loading...'}
                onChange={() => {}}
                language={getLanguageFor(activeTab)}
                readOnly={true}
                style={{ height: '100%', minHeight: '100%', fontSize: '13px', fontFamily: 'monospace' }}
              />
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default DebugTab;
