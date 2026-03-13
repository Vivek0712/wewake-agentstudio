import React from "react";

const sidebarStyle = {
  background: '#23272E',
  borderRadius: 12,
  padding: 24,
  minWidth: 220,
  maxWidth: 260,
  marginRight: 32,
  display: 'flex',
  flexDirection: 'column',
  gap: 32,
  height: 'fit-content',
};

const filterSectionStyle = {
  marginBottom: 24,
};

const filterTitleStyle = {
  color: '#A3BE8C',
  fontWeight: 700,
  fontSize: 16,
  marginBottom: 8,
};

const checkboxGroup = {
  display: 'flex',
  flexDirection: 'column',
  gap: 8,
  alignItems: 'flex-start',
};

const layoutStyle = {
  display: 'flex',
  flexDirection: 'row',
  alignItems: 'flex-start',
  maxWidth: 1100,
  margin: '0 auto',
  padding: 32,
  color: '#ECEFF4',
};

const contentStyle = {
  flex: 1,
  background: 'none',
  borderRadius: 12,
  padding: 0,
  minHeight: 300,
};

const searchBarContainer = {
  display: 'flex',
  justifyContent: 'center',
  margin: '0 auto 32px',
  width: '100%',
};

const searchBarStyle = {
  width: '100%',
  maxWidth: 600,
  padding: 16,
  borderRadius: 10,
  border: 'none',
  fontSize: 18,
  background: '#23272E',
  color: '#ECEFF4',
  boxShadow: '0 2px 8px #1116',
};

const domainList = [
  'Finance', 'Health', 'E-commerce', 'Education', 'Legal', 'Travel', 'Productivity', 'Entertainment', 'HR', 'Marketing'
];

const Marketplace = () => {
  return (
    <div>
      <h2 style={{ fontSize: 32, color: '#61dafb', marginBottom: 18, marginTop: 0, textAlign: 'center' }}>Marketplace</h2>
      <div style={searchBarContainer}>
        <input
          type="text"
          placeholder="Search agents, flows, tools..."
          style={searchBarStyle}
        />
      </div>
      <div style={layoutStyle}>
        <aside style={sidebarStyle}>
          <div style={filterSectionStyle}>
            <div style={filterTitleStyle}>Type</div>
            <div style={checkboxGroup}>
              <label><input type="checkbox" /> Agent</label>
              <label><input type="checkbox" /> Flow</label>
              <label><input type="checkbox" /> Tools</label>
            </div>
          </div>
          <div style={filterSectionStyle}>
            <div style={filterTitleStyle}>Feature</div>
            <div style={checkboxGroup}>
              <label><input type="checkbox" /> Multi agent</label>
              <label><input type="checkbox" /> Single Agent</label>
              <label><input type="checkbox" /> Swarm</label>
              <label><input type="checkbox" /> Graph</label>
              <label><input type="checkbox" /> Agentcore</label>
            </div>
          </div>
          <div style={filterSectionStyle}>
            <div style={filterTitleStyle}>Domain</div>
            <div style={checkboxGroup}>
              {domainList.map(domain => (
                <label key={domain}><input type="checkbox" /> {domain}</label>
              ))}
            </div>
          </div>
        </aside>
        <main style={contentStyle}>
          <div style={{ marginTop: 32, color: '#D8DEE9', textAlign: 'center' }}>
            <p style={{ fontSize: 20, opacity: 0.7 }}>Marketplace listings will appear here.</p>
          </div>
        </main>
      </div>
    </div>
  );
};

export default Marketplace; 