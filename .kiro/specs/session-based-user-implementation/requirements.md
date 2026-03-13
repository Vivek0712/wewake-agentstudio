# Session-Based User Implementation

## Overview

This document describes the implementation of session-based user identification where:
- **User information is persisted in the database** (`user-leads` table)
- **Session is managed in sessionStorage** (cleared on browser close or sign out)
- **All workflows are associated with the user who created them** (via `user_id`)
- **Sign out clears the session** and allows the next user to create workflows

## Key Changes

### Frontend Changes

1. **Replaced localStorage with sessionStorage**:
   - All user info storage now uses `sessionStorage` instead of `localStorage`
   - Session is cleared when browser closes or user signs out
   - User info is NOT persisted across browser sessions

2. **Updated Files**:
   - `frontend/src/contexts/AuthContext.js` - Uses sessionStorage
   - `frontend/src/components/UserInfoModal.js` - Stores in sessionStorage
   - `frontend/src/App.js` - Reads from sessionStorage, sign out clears it
   - `frontend/src/services/api/workflowApi.js` - Gets user_id from sessionStorage
   - `frontend/src/services/api/libraryApi.js` - Gets user_id from sessionStorage
   - `frontend/src/services/api/agentApi.js` - Gets user_id from sessionStorage
   - `frontend/src/services/api/marketplaceApi.js` - Gets user_id from sessionStorage

3. **Sign Out Functionality**:
   - Clears `sessionStorage.removeItem('wewake_user_info')`
   - Resets user state
   - Shows UserInfoModal again for next user
   - Dispatches event to notify all components

### Backend Verification

1. **Workflow Association**:
   - All workflows are created with `user_id` from request
   - `POST /api/workflows` extracts `user_id` from request body
   - `save_workflow_state()` stores workflow with `user_id` as partition key
   - DynamoDB table uses `user_id` as partition key for data isolation

2. **User Information**:
   - Stored in `user-leads` DynamoDB table
   - Primary Key: `user_id` (UUID)
   - GSI: `email-index` for email lookups
   - Persisted across sessions (unlike sessionStorage)

## How It Works

### User Flow

1. **First Visit**:
   - User sees `UserInfoModal`
   - Enters Name and Email
   - Frontend calls `/api/users/collect`
   - Backend creates/updates user in `user-leads` table
   - Backend returns `user_id`
   - Frontend stores `{user_id, name, email}` in `sessionStorage`

2. **Creating Workflows**:
   - User creates workflow
   - Frontend includes `user_id` from sessionStorage in request
   - Backend stores workflow with `user_id` as partition key
   - Workflow is permanently associated with that user

3. **Sign Out**:
   - User clicks "Sign Out"
   - `sessionStorage.removeItem('wewake_user_info')` clears session
   - User state is reset
   - `UserInfoModal` is shown again
   - Next user can now provide their info and create workflows

4. **Browser Close**:
   - `sessionStorage` is automatically cleared
   - Next browser session requires new user info

### Data Persistence

- **User Information**: Persisted in `user-leads` DynamoDB table
  - Survives browser close
  - Can be retrieved by email lookup
  - Same email returns same `user_id`

- **Session Information**: Stored in `sessionStorage`
  - Cleared on browser close
  - Cleared on sign out
  - NOT persisted across sessions

- **Workflows**: Persisted in `dev-agentic-workflows` DynamoDB table
  - Partition Key: `user_id`
  - Sort Key: `workflow_id`
  - Permanently associated with creator

## Benefits

1. **Data Isolation**: Each user's workflows are isolated by `user_id`
2. **Session Management**: Clear separation between sessions
3. **Privacy**: Session cleared on browser close or sign out
4. **Multi-User Support**: Multiple users can use same browser (one at a time)
5. **Workflow Ownership**: All workflows permanently associated with creator

## API Endpoints

### User Collection
- **POST** `/api/users/collect`
  - Body: `{name: string, email: string}`
  - Returns: `{success: bool, user_id: string, message: string}`
  - Creates/updates user in `user-leads` table

### Workflow Creation
- **POST** `/api/workflows`
  - Body: `{user_id: string, name: string, ...}`
  - Stores workflow with `user_id` as partition key
  - Workflow permanently associated with creator

## Testing

1. **Test Session Management**:
   - Enter user info → Check sessionStorage
   - Create workflow → Verify `user_id` in request
   - Sign out → Verify sessionStorage cleared
   - Enter new user info → Verify new session

2. **Test Workflow Association**:
   - Create workflow as User A
   - Sign out
   - Sign in as User B
   - Verify User B cannot see User A's workflows
   - Create workflow as User B
   - Verify workflows are isolated by `user_id`

3. **Test Browser Close**:
   - Enter user info
   - Close browser
   - Reopen browser
   - Verify UserInfoModal shown again (session cleared)

## Migration Notes

- Existing workflows remain associated with their creators
- User information in `user-leads` table is preserved
- No data migration needed
- SessionStorage will be empty on first load after update

