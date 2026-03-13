import React from 'react';
import { render, screen, fireEvent } from '@testing-library/react';
import InformativeActionModal from './InformativeActionModal';

// Mock the Modal and Button components
jest.mock('./Modal', () => {
  return function MockModal({ isOpen, onClose, title, children }) {
    if (!isOpen) return null;
    return (
      <div data-testid="modal">
        <div data-testid="modal-title">{title}</div>
        <button data-testid="modal-close" onClick={onClose}>Close</button>
        {children}
      </div>
    );
  };
});

jest.mock('./Button', () => {
  return function MockButton({ children, onClick, variant, loading, disabled }) {
    return (
      <button 
        data-testid={`button-${variant || 'default'}`}
        onClick={onClick}
        disabled={disabled || loading}
      >
        {children}
      </button>
    );
  };
});

describe('InformativeActionModal', () => {
  const defaultProps = {
    isOpen: true,
    onClose: jest.fn(),
    action: 'publish',
    itemName: 'Test Item',
    itemType: 'workflow',
    onConfirm: jest.fn(),
    loading: false
  };

  it('renders with correct title for publish action', () => {
    render(<InformativeActionModal {...defaultProps} action="publish" />);
    expect(screen.getByTestId('modal-title')).toHaveTextContent('Publish to Marketplace');
  });

  it('renders with correct title for unpublish action', () => {
    render(<InformativeActionModal {...defaultProps} action="unpublish" />);
    expect(screen.getByTestId('modal-title')).toHaveTextContent('Unpublish from Marketplace');
  });

  it('renders with correct title for archive action', () => {
    render(<InformativeActionModal {...defaultProps} action="archive" />);
    expect(screen.getByTestId('modal-title')).toHaveTextContent('Archive Item');
  });

  it('renders with correct title for unarchive action', () => {
    render(<InformativeActionModal {...defaultProps} action="unarchive" />);
    expect(screen.getByTestId('modal-title')).toHaveTextContent('Unarchive Item');
  });

  it('renders with correct title for clone action', () => {
    render(<InformativeActionModal {...defaultProps} action="clone" />);
    expect(screen.getByTestId('modal-title')).toHaveTextContent('Clone to Draft');
  });

  it('renders with correct title for extract action', () => {
    render(<InformativeActionModal {...defaultProps} action="extract" />);
    expect(screen.getByTestId('modal-title')).toHaveTextContent('Extract Agents');
  });

  it('renders with correct title for moveToDraft action', () => {
    render(<InformativeActionModal {...defaultProps} action="moveToDraft" />);
    expect(screen.getByTestId('modal-title')).toHaveTextContent('Move to Draft');
  });

  it('displays item name in description', () => {
    render(<InformativeActionModal {...defaultProps} itemName="My Test Workflow" />);
    expect(screen.getByText(/My Test Workflow/)).toBeInTheDocument();
  });

  it('shows benefits section for actions with benefits', () => {
    render(<InformativeActionModal {...defaultProps} action="publish" />);
    expect(screen.getByText('Benefits')).toBeInTheDocument();
  });

  it('shows considerations section for actions with considerations', () => {
    render(<InformativeActionModal {...defaultProps} action="publish" />);
    expect(screen.getByText('What to Expect')).toBeInTheDocument();
  });

  it('shows danger zone for delete action', () => {
    render(<InformativeActionModal {...defaultProps} action="delete" />);
    expect(screen.getByText('Warning')).toBeInTheDocument();
  });

  it('calls onClose when cancel button is clicked', () => {
    render(<InformativeActionModal {...defaultProps} />);
    const cancelButton = screen.getByTestId('button-outline');
    fireEvent.click(cancelButton);
    expect(defaultProps.onClose).toHaveBeenCalled();
  });

  it('calls onConfirm when primary button is clicked', () => {
    render(<InformativeActionModal {...defaultProps} />);
    const confirmButton = screen.getByTestId('button-primary');
    fireEvent.click(confirmButton);
    expect(defaultProps.onConfirm).toHaveBeenCalled();
  });

  it('disables buttons when loading', () => {
    render(<InformativeActionModal {...defaultProps} loading={true} />);
    const cancelButton = screen.getByTestId('button-outline');
    const confirmButton = screen.getByTestId('button-primary');
    expect(cancelButton).toBeDisabled();
    expect(confirmButton).toBeDisabled();
  });

  it('renders custom content when provided', () => {
    const customContent = <div data-testid="custom-content">Custom content here</div>;
    render(<InformativeActionModal {...defaultProps} customContent={customContent} />);
    expect(screen.getByTestId('custom-content')).toBeInTheDocument();
  });

  it('handles unknown action gracefully', () => {
    render(<InformativeActionModal {...defaultProps} action="unknown" />);
    expect(screen.getByTestId('modal-title')).toHaveTextContent('Confirm Action');
  });
});
