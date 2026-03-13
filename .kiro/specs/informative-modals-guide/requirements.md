# Informative Action Modals Guide

## Overview

This guide documents the new informative modal system that provides clear explanations and guidance for all CTA (Call-to-Action) operations in the WeWake Agent Studio platform. The system ensures users understand the implications of their actions before proceeding.

## Components

### InformativeActionModal

The main component that provides consistent, informative modals for all action types.

**Location:** `frontend/src/components/ui/InformativeActionModal.js`

**Props:**
- `isOpen` (boolean): Controls modal visibility
- `onClose` (function): Called when modal is closed
- `action` (string): The type of action being performed
- `itemName` (string): Name of the item being acted upon
- `itemType` (string): Type of item (workflow, agent, etc.)
- `onConfirm` (function): Called when action is confirmed
- `loading` (boolean): Shows loading state
- `customContent` (ReactNode): Optional custom content to display
- `showDangerZone` (boolean): Force danger zone display
- `dangerMessage` (string): Custom danger message

## Supported Actions

### 1. Publish to Marketplace (`publish`)
- **Icon:** 🌐
- **Color:** Blue
- **Description:** Makes items publicly available
- **Benefits:**
  - Make your work available to the community
  - Gain visibility and recognition
  - Help others discover and use your creation
  - Contribute to the ecosystem
- **Considerations:**
  - Your private configuration will be sanitized for security
  - Environment variables will be replaced with placeholders
  - Sensitive data will be removed
  - You can unpublish anytime from your library

### 2. Unpublish from Marketplace (`unpublish`)
- **Icon:** 🔒
- **Color:** Amber
- **Description:** Removes items from public view
- **Benefits:**
  - Remove from public view immediately
  - Keep your private copy in the library
  - Maintain full control over your work
  - Can republish anytime later
- **Considerations:**
  - Item will no longer be visible to the public
  - Existing users can still access their copies
  - Your private configuration remains intact
  - No data will be lost

### 3. Archive Item (`archive`)
- **Icon:** 📦
- **Color:** Gray
- **Description:** Moves items to archived status
- **Benefits:**
  - Organize your workspace better
  - Keep items for future reference
  - Reduce clutter in active workflows
  - Easy to restore when needed
- **Considerations:**
  - Item will be moved to archived status
  - Can be unarchived anytime
  - No data will be lost
  - Still accessible for editing

### 4. Unarchive Item (`unarchive`)
- **Icon:** 📤
- **Color:** Green
- **Description:** Restores items to active status
- **Benefits:**
  - Restore to active workflows
  - Make it available for editing
  - Return to normal workflow status
  - Ready for immediate use
- **Considerations:**
  - Item will return to draft status
  - All data and configurations preserved
  - Ready for immediate editing
  - No changes to content

### 5. Delete Item (`delete`)
- **Icon:** 🗑️
- **Color:** Red
- **Description:** Permanently removes items
- **Benefits:**
  - Free up storage space
  - Remove unused items
  - Clean up your workspace
  - Maintain organization
- **Considerations:**
  - This action cannot be undone
  - All data will be permanently lost
  - No recovery possible
  - Consider archiving instead
- **Danger Zone:** Yes

### 6. Clone to Draft (`clone`)
- **Icon:** 📋
- **Color:** Purple
- **Description:** Creates a copy for modification
- **Benefits:**
  - Create a copy for modification
  - Preserve the original item
  - Customize for your needs
  - Start with a working foundation
- **Considerations:**
  - A new draft workflow will be created
  - Original item remains unchanged
  - You can modify the clone freely
  - No connection to original after cloning

### 7. Extract Agents (`extract`)
- **Icon:** 🔧
- **Color:** Cyan
- **Description:** Extracts individual agents from workflows
- **Benefits:**
  - Get individual agents from workflow
  - Reuse agents in other workflows
  - Modify agents independently
  - Build new workflows faster
- **Considerations:**
  - Each agent will become a separate item
  - Original workflow remains unchanged
  - Agents will be available in your library
  - You can customize each agent

### 8. Move to Draft (`moveToDraft`)
- **Icon:** 📝
- **Color:** Indigo
- **Description:** Moves items back to draft status
- **Benefits:**
  - Make item editable again
  - Modify configurations
  - Update content and settings
  - Prepare for republishing
- **Considerations:**
  - Item will return to draft status
  - All configurations preserved
  - Ready for immediate editing
  - Can be republished later

## Implementation Examples

### Basic Usage

```jsx
import { InformativeActionModal } from '../ui';

<InformativeActionModal
  isOpen={showModal}
  onClose={() => setShowModal(false)}
  action="publish"
  itemName="My Workflow"
  itemType="workflow"
  onConfirm={handlePublish}
  loading={isPublishing}
/>
```

### With Custom Content

```jsx
<InformativeActionModal
  isOpen={showCloneModal}
  onClose={() => setShowCloneModal(false)}
  action="clone"
  itemName={item.name}
  itemType={item.type}
  onConfirm={handleClone}
  customContent={
    <div className="form-group">
      <label>New Name:</label>
      <input
        value={newName}
        onChange={(e) => setNewName(e.target.value)}
        placeholder="Enter new name"
      />
    </div>
  }
/>
```

## Integration Points

### Library Dashboard
- **Publish to Marketplace:** Uses informative modal with publish action
- **Location:** `frontend/src/components/Library/LibraryDashboard.js`

### Enhanced Workflows Dashboard
- **Archive/Unarchive:** Uses informative modal with archive/unarchive actions
- **Location:** `frontend/src/components/EnhancedWorkflowsDashboard.js`

### Workflow Details Modal
- **Archive/Unarchive:** Uses informative modal with archive/unarchive actions
- **Location:** `frontend/src/components/workflows/WorkflowDetailsModal.js`

### Library Details Modal
- **Unpublish from Marketplace:** Uses informative modal with unpublish action
- **Move to Draft:** Uses informative modal with moveToDraft action
- **Location:** `frontend/src/components/Library/LibraryDetailsModal.js`

### Marketplace
- **Clone to Draft:** Uses informative modal with clone action and custom content
- **Location:** `frontend/src/components/Marketplace/Marketplace.js`

### Agent Extraction Modal
- **Extract Agents:** Uses informative modal with extract action
- **Location:** `frontend/src/components/workflows/AgentExtractionModal.js`

## UI/UX Features

### Visual Design
- **Consistent styling** with the existing design system
- **Color-coded sections** for different types of information
- **Icons** for each action type for quick recognition
- **Responsive design** that works on all screen sizes

### Information Architecture
- **Benefits section:** Green background, explains positive outcomes
- **Considerations section:** Blue background, explains what to expect
- **Warning section:** Amber background, explains potential risks
- **Danger zone:** Red background, for destructive actions

### Accessibility
- **Keyboard navigation** support
- **Screen reader** friendly content structure
- **Focus management** for modal interactions
- **Clear button labels** and descriptions

## Testing

### Unit Tests
- **Location:** `frontend/src/components/ui/InformativeActionModal.test.js`
- **Coverage:** All action types, props, and interactions
- **Mocking:** Modal and Button components for isolated testing

### Test Cases
- Renders correct title for each action type
- Displays item name in description
- Shows appropriate sections (benefits, considerations, warnings)
- Handles button interactions correctly
- Manages loading states properly
- Supports custom content
- Gracefully handles unknown actions

## Best Practices

### When to Use
- **Always use** for destructive actions (delete, unpublish)
- **Always use** for actions that change item status (archive, publish)
- **Always use** for actions that create copies (clone, extract)
- **Consider using** for any action that might have unexpected consequences

### Content Guidelines
- **Be specific** about what will happen
- **Explain benefits** to encourage positive actions
- **Warn about risks** for destructive actions
- **Use clear language** that non-technical users can understand
- **Keep content concise** but informative

### Implementation Guidelines
- **Consistent naming** for action types
- **Proper error handling** in onConfirm functions
- **Loading states** for async operations
- **Accessibility attributes** for screen readers
- **Responsive design** considerations

## Future Enhancements

### Planned Features
- **Action history** tracking
- **Undo functionality** for certain actions
- **Bulk operations** support
- **Custom action types** for plugins
- **Analytics integration** for user behavior tracking

### Potential Improvements
- **Progressive disclosure** for complex actions
- **Contextual help** integration
- **Video tutorials** for complex workflows
- **Smart defaults** based on user behavior
- **A/B testing** for different modal content

## Troubleshooting

### Common Issues
1. **Modal not showing:** Check `isOpen` prop and parent component state
2. **Action not working:** Verify `onConfirm` function is properly implemented
3. **Styling issues:** Ensure CSS classes are properly imported
4. **Accessibility problems:** Check ARIA attributes and keyboard navigation

### Debug Tips
- Use browser dev tools to inspect modal structure
- Check console for JavaScript errors
- Verify props are being passed correctly
- Test with different action types and content

## Conclusion

The informative modal system provides a consistent, user-friendly way to handle all CTA actions in the WeWake Agent Studio platform. By providing clear explanations and guidance, users can make informed decisions about their actions, reducing errors and improving the overall user experience.

The system is designed to be extensible, allowing new action types to be easily added while maintaining consistency with the existing design and behavior patterns.
