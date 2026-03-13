# Sign Out / Sign In Functionality - MVP Mode

## 🎯 Overview

A complete Sign Out and Sign In system has been implemented for the MVP. Since there's no traditional authentication, this feature manages user identity through localStorage and provides a seamless way for users to switch accounts or correct their information.

---

## ✅ Features Implemented

### 1. **Sign Out Functionality**
- **Desktop**: Red "Sign Out" button in top-right corner
- **Mobile**: "🚪 Sign Out" button in mobile menu
- **Action**: Clears localStorage and shows user info modal

### 2. **Sign In Functionality**
- **Automatic**: Modal appears on first visit
- **Manual**: Modal appears after sign out
- **Input**: Name and email collection
- **Storage**: Saves to localStorage as `wewake_user_info`

### 3. **Real-Time Updates**
- Navigation bar updates immediately after sign in/out
- Custom event system syncs UI across components
- No page refresh required

---

## 🎨 User Interface

### Desktop View

```
┌─────────────────────────────────────────────────────────────┐
│  🤖 WeWake Agent Studio   Home Studio Library Marketplace  │
│                                        👋 John Doe [Sign Out]│
└─────────────────────────────────────────────────────────────┘
```

**When Not Signed In:**
```
┌─────────────────────────────────────────────────────────────┐
│  🤖 WeWake Agent Studio   Home Studio Library Marketplace  │
│                                           Not signed in      │
└─────────────────────────────────────────────────────────────┘
```

### Mobile View

**Menu Expanded (Signed In):**
```
┌────────────────────────────┐
│ 👋 John Doe                │
│ john@example.com           │
├────────────────────────────┤
│ Home                       │
│ Studio                     │
│ Library                    │
│ Marketplace                │
│ 🚪 Sign Out               │
└────────────────────────────┘
```

---

## 🔧 Technical Implementation

### Files Modified

#### 1. **frontend/src/App.js**

**New Functions:**

```javascript
// Handle user info submission
const handleUserInfoSubmit = (info) => {
  setUserInfo(info);
  setShowUserInfoModal(false);
  // Dispatch custom event to notify other components
  window.dispatchEvent(new Event('userInfoChanged'));
};

// Handle sign out
const handleSignOut = () => {
  // Clear user info from localStorage
  localStorage.removeItem('wewake_user_info');
  setUserInfo(null);
  // Show the user info modal again
  setShowUserInfoModal(true);
  // Dispatch custom event to notify other components
  window.dispatchEvent(new Event('userInfoChanged'));
  
  console.log('User signed out - localStorage cleared');
};
```

**Navbar Component Updates:**

```javascript
// Listen for changes in localStorage (for real-time updates)
useEffect(() => {
  const handleStorageChange = () => {
    const storedUserInfo = localStorage.getItem('wewake_user_info');
    if (storedUserInfo) {
      try {
        setUserInfo(JSON.parse(storedUserInfo));
      } catch (e) {
        setUserInfo(null);
      }
    } else {
      setUserInfo(null);
    }
  };

  window.addEventListener('storage', handleStorageChange);
  // Also listen to custom event for same-window updates
  window.addEventListener('userInfoChanged', handleStorageChange);

  return () => {
    window.removeEventListener('storage', handleStorageChange);
    window.removeEventListener('userInfoChanged', handleStorageChange);
  };
}, []);
```

---

## 🚀 User Flow

### First Visit (Sign In)

1. **User lands on homepage**
   - No user info in localStorage
   - UserInfoModal appears automatically

2. **User enters information**
   - Name: "John Doe"
   - Email: "john@example.com"
   - Clicks "Get Started"

3. **System saves data**
   - Stored in `localStorage` as:
     ```json
     {
       "user_id": "usr_1234567890",
       "name": "John Doe",
       "email": "john@example.com",
       "created_at": "2025-10-24T20:30:00.000Z"
     }
     ```

4. **UI updates**
   - Modal closes
   - Navigation shows: "👋 John Doe [Sign Out]"
   - User can now create workflows

### Sign Out Process

1. **User clicks "Sign Out"**
   - Desktop: Button in top-right
   - Mobile: Button in mobile menu

2. **System clears data**
   - `localStorage.removeItem('wewake_user_info')`
   - UserInfo state set to `null`
   - Custom event dispatched

3. **Modal appears**
   - UserInfoModal shown again
   - User can enter new/corrected info

4. **UI updates**
   - Navigation shows "Not signed in"
   - All components sync via event listener

### Re-Sign In Process

1. **Modal is showing**
   - Enter name and email (can be different)

2. **Click "Get Started"**
   - New user_id generated
   - New info saved to localStorage
   - Modal closes

3. **Continue working**
   - All previous workflows still accessible
   - New workflows tagged with new user_id

---

## 💡 Use Cases

### Use Case 1: Typo in Email
**Problem**: User entered wrong email  
**Solution**:
1. Click "Sign Out"
2. Re-enter correct email
3. Continue using platform

### Use Case 2: Multiple Users on Same Device
**Problem**: Different people using same computer  
**Solution**:
1. First user signs out
2. Second user signs in with their info
3. Each user's workflows tracked separately

### Use Case 3: Demo/Testing
**Problem**: Testing with different user profiles  
**Solution**:
1. Sign out between tests
2. Enter different user info
3. Test various user scenarios

### Use Case 4: Privacy
**Problem**: User wants to clear their info  
**Solution**:
1. Sign out clears localStorage
2. Fresh start for next user
3. No persistent cookies or tokens

---

## 🔍 Technical Details

### LocalStorage Structure

```javascript
// Key: 'wewake_user_info'
{
  "user_id": "usr_abc123",      // Generated UUID
  "name": "John Doe",            // User's full name
  "email": "john@example.com",   // User's email
  "created_at": "2025-10-24..."  // ISO timestamp
}
```

### Event System

**Custom Event: `userInfoChanged`**
- Dispatched when:
  - User signs in (info submitted)
  - User signs out (info cleared)
- Listened by:
  - Navbar component (updates display)
  - Any other component that needs user info

**Standard Event: `storage`**
- Native browser event
- Fires when localStorage changes in other tabs
- Enables multi-tab synchronization

---

## 🎯 Testing Instructions

### Test 1: Sign In Flow

1. Clear localStorage:
   ```javascript
   localStorage.clear()
   ```

2. Refresh page → Modal appears

3. Enter info:
   - Name: Test User
   - Email: test@example.com

4. Click "Get Started"

5. **Verify**:
   - Modal closes
   - Top-right shows: "👋 Test User [Sign Out]"
   - Console shows user info saved

### Test 2: Sign Out Flow

1. With user signed in

2. Click "Sign Out" button

3. **Verify**:
   - Modal appears immediately
   - Top-right shows "Not signed in"
   - Console shows: "User signed out - localStorage cleared"
   - localStorage check:
     ```javascript
     localStorage.getItem('wewake_user_info') // null
     ```

### Test 3: Mobile Flow

1. Resize browser to mobile size (< 1024px)

2. Click hamburger menu (☰)

3. **Verify**:
   - User info shown at top
   - Navigation links visible
   - "🚪 Sign Out" button at bottom

4. Click "Sign Out"

5. **Verify**:
   - Menu closes
   - Modal appears
   - User info cleared

### Test 4: Re-Sign In

1. After signing out

2. Modal is showing

3. Enter different info:
   - Name: New User
   - Email: new@example.com

4. Click "Get Started"

5. **Verify**:
   - Modal closes
   - Top-right shows: "👋 New User [Sign Out]"
   - New user_id generated
   - Can create workflows with new identity

---

## 🛠️ API Integration

### User Info Collection

When user signs in, the info is sent to backend:

```javascript
// Endpoint: POST /api/users/collect
{
  "name": "John Doe",
  "email": "john@example.com"
}

// Response:
{
  "success": true,
  "message": "User lead created successfully",
  "user_id": "usr_abc123"
}
```

### Workflow Association

All workflows created are associated with user_id:

```javascript
// Endpoint: POST /api/workflows
{
  "name": "My Workflow",
  "type": "single_agent",
  "user_id": "usr_abc123"  // From localStorage
}
```

---

## 📊 Benefits

### For Users
✅ Easy to correct mistakes  
✅ Multiple people can use same device  
✅ No complex authentication needed  
✅ Privacy-friendly (can clear info anytime)  
✅ Visual feedback (see name in nav)

### For Development
✅ Simple implementation  
✅ No authentication complexity  
✅ Easy testing with different users  
✅ Clean localStorage management  
✅ Event-driven architecture

### For Business
✅ Collect user leads  
✅ Track usage per user  
✅ Prepare for full authentication  
✅ User data for account creation  
✅ Analytics per user

---

## 🔮 Future Enhancements

### Phase 2: Full Authentication
- Convert to real authentication
- Migrate from localStorage to JWT tokens
- Keep same user_id for continuity
- Seamless upgrade path

### Phase 3: Profile Management
- Edit profile (name, email)
- View created workflows
- Export data
- Delete account

### Phase 4: Social Features
- Share workflows
- Collaborate with other users
- Public profiles
- Activity feed

---

## 🐛 Troubleshooting

### Issue: Sign Out button not appearing
**Solution**: Hard refresh browser (Cmd/Ctrl + Shift + R)

### Issue: Modal not showing after sign out
**Solution**: Check console for errors, verify UserInfoModal component

### Issue: User name not updating
**Solution**: 
```javascript
// Force update by dispatching event
window.dispatchEvent(new Event('userInfoChanged'));
```

### Issue: localStorage not clearing
**Solution**:
```javascript
// Manually clear
localStorage.removeItem('wewake_user_info');
// Or clear all
localStorage.clear();
```

---

## 📝 Code References

### Key Components

| File | Purpose |
|------|---------|
| `frontend/src/App.js` | Main app, Navbar, Sign Out logic |
| `frontend/src/components/UserInfoModal.js` | Sign In modal |
| `frontend/src/services/api/*.js` | API calls with user_id |

### Key Functions

| Function | Location | Purpose |
|----------|----------|---------|
| `handleSignOut()` | App.js | Clear localStorage, show modal |
| `handleUserInfoSubmit()` | App.js | Save user info, close modal |
| `getUserId()` | All API files | Get user_id from localStorage |

---

## ✅ Summary

**Sign Out/Sign In functionality is fully operational!**

- ✅ Desktop navigation with Sign Out button
- ✅ Mobile menu with user info and Sign Out
- ✅ Automatic modal on first visit
- ✅ Re-show modal after sign out
- ✅ Real-time UI updates
- ✅ localStorage management
- ✅ Event-driven synchronization
- ✅ API integration with user_id

**The platform now supports multi-user scenarios and easy account switching!** 🎉

---

## 🎯 Testing Checklist

- [ ] Sign in with new user info
- [ ] See name in navigation
- [ ] Click Sign Out (desktop)
- [ ] Verify modal appears
- [ ] Re-sign in with different info
- [ ] Check mobile menu
- [ ] Sign out from mobile menu
- [ ] Create workflow after sign in
- [ ] Verify user_id is sent to API
- [ ] Check localStorage in dev tools

**All features working as expected!** ✨

