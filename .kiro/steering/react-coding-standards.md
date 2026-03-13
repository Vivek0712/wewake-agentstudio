---
inclusion: fileMatch
fileMatchPattern: "**/*.{js,jsx}"
---

# React Coding Standards for WeWake AgentStudio

## Component Structure

- Use functional components with hooks, not class components
- One component per file
- Name files with PascalCase matching component name
- Export component as default at end of file

Example:
```javascript
import React, { useState, useEffect } from 'react';

function AgentCard({ agent, onSelect }) {
  const [isHovered, setIsHovered] = useState(false);
  
  return (
    <div className="agent-card">
      {/* Component JSX */}
    </div>
  );
}

export default AgentCard;
```

## Hooks Usage

- Use useState for component state
- Use useEffect for side effects
- Use useCallback for memoized callbacks
- Use useMemo for expensive computations
- Custom hooks should start with 'use' prefix

Example:
```javascript
function WorkflowsDashboard() {
  const [workflows, setWorkflows] = useState([]);
  const [loading, setLoading] = useState(true);
  
  useEffect(() => {
    fetchWorkflows();
  }, []); // Empty dependency array for mount only
  
  const handleDelete = useCallback((id) => {
    deleteWorkflow(id);
  }, []);
  
  return <div>{/* JSX */}</div>;
}
```

## Props and PropTypes

- Destructure props in function parameters
- Use descriptive prop names
- Document complex props with comments
- Provide default values for optional props

Example:
```javascript
function AgentBuilder({ 
  initialConfig = {}, 
  onSave, 
  onCancel,
  isEditMode = false 
}) {
  // Component logic
}
```

## State Management

- Keep state as local as possible
- Lift state up only when necessary
- Use context for deeply nested props
- Consider Redux for complex global state

Example:
```javascript
// Local state
const [formData, setFormData] = useState({});

// Context for user info
const { userInfo } = useContext(UserContext);

// Update state immutably
setFormData(prev => ({ ...prev, name: newName }));
```

## Event Handlers

- Name handlers with 'handle' prefix
- Use arrow functions for inline handlers
- Prevent default when needed
- Debounce expensive operations

Example:
```javascript
const handleSubmit = (e) => {
  e.preventDefault();
  submitForm(formData);
};

const handleSearch = debounce((query) => {
  searchItems(query);
}, 300);
```

## Styling

- Use Tailwind CSS utility classes
- Keep inline styles minimal
- Use className, not class
- Conditional classes with template literals

Example:
```javascript
<div className={`
  px-4 py-2 rounded-lg
  ${isActive ? 'bg-cyan-500 text-white' : 'bg-gray-200 text-gray-700'}
  ${isDisabled && 'opacity-50 cursor-not-allowed'}
`}>
  Content
</div>
```

## API Calls

- Use async/await, not .then()
- Handle errors with try/catch
- Show loading states
- Cancel requests on unmount

Example:
```javascript
useEffect(() => {
  let cancelled = false;
  
  async function fetchData() {
    setLoading(true);
    try {
      const data = await api.getWorkflows();
      if (!cancelled) {
        setWorkflows(data);
      }
    } catch (error) {
      if (!cancelled) {
        setError(error.message);
      }
    } finally {
      if (!cancelled) {
        setLoading(false);
      }
    }
  }
  
  fetchData();
  
  return () => {
    cancelled = true;
  };
}, []);
```

## Conditional Rendering

- Use ternary for simple conditions
- Use && for conditional display
- Extract complex conditions to variables
- Use early returns for guards

Example:
```javascript
// Simple ternary
{isLoading ? <Spinner /> : <Content />}

// Conditional display
{error && <ErrorMessage message={error} />}

// Complex condition
const shouldShowButton = isLoggedIn && hasPermission && !isDisabled;
{shouldShowButton && <Button />}

// Early return
if (!data) return <EmptyState />;
```

## Component Organization

```javascript
// 1. Imports
import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../services/api';

// 2. Component definition
function MyComponent({ prop1, prop2 }) {
  // 3. Hooks
  const [state, setState] = useState(null);
  const navigate = useNavigate();
  
  // 4. Effects
  useEffect(() => {
    // Effect logic
  }, []);
  
  // 5. Event handlers
  const handleClick = () => {
    // Handler logic
  };
  
  // 6. Render helpers
  const renderItem = (item) => {
    return <div>{item.name}</div>;
  };
  
  // 7. Early returns
  if (!state) return <Loading />;
  
  // 8. Main render
  return (
    <div>
      {/* JSX */}
    </div>
  );
}

// 9. Export
export default MyComponent;
```

## Error Boundaries

- Wrap components that might error
- Provide fallback UI
- Log errors for debugging

Example:
```javascript
class ErrorBoundary extends React.Component {
  state = { hasError: false };
  
  static getDerivedStateFromError(error) {
    return { hasError: true };
  }
  
  componentDidCatch(error, errorInfo) {
    console.error('Error caught:', error, errorInfo);
  }
  
  render() {
    if (this.state.hasError) {
      return <ErrorFallback />;
    }
    return this.props.children;
  }
}
```

## Performance Optimization

- Use React.memo for expensive components
- Use useCallback for functions passed as props
- Use useMemo for expensive calculations
- Lazy load routes and large components

Example:
```javascript
// Memoized component
const AgentCard = React.memo(({ agent }) => {
  return <div>{agent.name}</div>;
});

// Lazy loading
const Marketplace = React.lazy(() => import('./Marketplace'));
```

## Testing

- Write tests for all components
- Test user interactions
- Test error states
- Use React Testing Library

Example:
```javascript
import { render, screen, fireEvent } from '@testing-library/react';
import AgentCard from './AgentCard';

test('renders agent name', () => {
  const agent = { name: 'Test Agent' };
  render(<AgentCard agent={agent} />);
  expect(screen.getByText('Test Agent')).toBeInTheDocument();
});

test('calls onSelect when clicked', () => {
  const handleSelect = jest.fn();
  render(<AgentCard agent={agent} onSelect={handleSelect} />);
  fireEvent.click(screen.getByRole('button'));
  expect(handleSelect).toHaveBeenCalledWith(agent.id);
});
```

## Project-Specific Guidelines

### API Integration

- Use centralized API service files
- Store API URL in environment variables
- Include user_id in all authenticated requests
- Handle 401 errors globally

### Modal Components

- Use consistent modal structure
- Provide onClose callback
- Handle escape key and backdrop clicks
- Focus management for accessibility

### Form Handling

- Validate inputs before submission
- Show validation errors inline
- Disable submit during processing
- Clear form after successful submission

### Navigation

- Use React Router for routing
- Highlight active navigation items
- Preserve state during navigation
- Handle 404 pages gracefully

### User Session

- Store user info in sessionStorage
- Check for user info on mount
- Show user info modal if missing
- Handle sign out properly
