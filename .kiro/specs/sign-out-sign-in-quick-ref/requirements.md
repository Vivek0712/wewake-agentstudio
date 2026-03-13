# Sign Out / Sign In - Quick Reference

## 🎯 What You'll See

### Before Sign In
```
┌────────────────────────────────────────────────────┐
│                                                    │
│              WeWake Agent Studio                   │
│                                                    │
│     ┌──────────────────────────────────┐          │
│     │  Welcome! Let's Get Started      │          │
│     │                                  │          │
│     │  Name:  [________________]       │          │
│     │  Email: [________________]       │          │
│     │                                  │          │
│     │         [Get Started]            │          │
│     └──────────────────────────────────┘          │
│                                                    │
└────────────────────────────────────────────────────┘
```

### After Sign In (Desktop)
```
┌─────────────────────────────────────────────────────────────┐
│  🤖 WeWake    Home  Studio  Library  Marketplace            │
│                                    👋 John Doe [Sign Out] ← │
└─────────────────────────────────────────────────────────────┘
                                                  ↑
                                             Click here!
```

### After Sign In (Mobile)
```
┌──────────────────────┐
│  🤖 WeWake      [☰] ← Tap this
└──────────────────────┘

Menu Opens:
┌────────────────────────┐
│ 👋 John Doe            │ ← Your info
│ john@example.com       │
├────────────────────────┤
│ Home                   │
│ Studio                 │
│ Library                │
│ Marketplace            │
├────────────────────────┤
│ 🚪 Sign Out           │ ← Tap to sign out
└────────────────────────┘
```

---

## 🚀 Quick Actions

### Action 1: First Time Sign In
1. **Open** → http://localhost:3000
2. **See** → Modal appears automatically
3. **Enter** → Your name and email
4. **Click** → "Get Started"
5. **Done** → Your name appears in top-right

### Action 2: Sign Out (Desktop)
1. **Look** → Top-right corner
2. **Find** → Red "Sign Out" button
3. **Click** → Button
4. **See** → Modal appears again
5. **Done** → Ready to sign in as someone else

### Action 3: Sign Out (Mobile)
1. **Tap** → Hamburger menu (☰)
2. **Scroll** → To bottom
3. **Find** → "🚪 Sign Out"
4. **Tap** → Button
5. **See** → Modal appears again
6. **Done** → Ready to sign in as someone else

### Action 4: Switch Users
1. **Click** → "Sign Out"
2. **Enter** → Different name/email
3. **Click** → "Get Started"
4. **Done** → New identity active

---

## 💡 Use Cases

| Scenario | Solution |
|----------|----------|
| **Typo in email** | Sign out → Re-enter correct email |
| **Multiple users** | Sign out between users |
| **Testing** | Sign out → Test as different user |
| **Privacy** | Sign out to clear your info |
| **Demo** | Sign out → Fresh start for demo |

---

## 🎨 Visual Indicators

### Signed In State
```
Navigation Bar:
  Desktop: 👋 John Doe [Sign Out]
  Mobile:  👋 John Doe
           john@example.com
           [🚪 Sign Out]
```

### Signed Out State
```
Navigation Bar:
  Desktop: Not signed in
  Modal:   [Sign In Form Visible]
```

---

## ⚡ Quick Tips

1. **Hard Refresh** after deployment:
   - Mac: `Cmd + Shift + R`
   - Windows: `Ctrl + Shift + R`

2. **Check localStorage** (dev tools):
   ```javascript
   localStorage.getItem('wewake_user_info')
   ```

3. **Clear everything**:
   ```javascript
   localStorage.clear()
   ```

4. **Force modal** (for testing):
   ```javascript
   localStorage.removeItem('wewake_user_info')
   location.reload()
   ```

---

## ✅ Testing Checklist

- [ ] Page loads → Modal appears
- [ ] Enter name/email → Click "Get Started"
- [ ] See name in navigation
- [ ] Click "Sign Out" (desktop)
- [ ] Modal appears again
- [ ] Enter different info
- [ ] New name appears
- [ ] Open mobile menu
- [ ] See user info in menu
- [ ] Tap "Sign Out" in menu
- [ ] Modal appears

---

## 🔧 Troubleshooting

| Problem | Solution |
|---------|----------|
| Sign Out button not visible | Hard refresh browser |
| Modal doesn't appear | Clear localStorage and refresh |
| Name not updating | Click Sign Out and sign in again |
| Mobile menu not showing user | Check screen width < 1024px |

---

## 📱 Responsive Behavior

| Screen Size | Navigation | Sign Out Location |
|-------------|-----------|-------------------|
| **Desktop** (≥1024px) | Full nav bar | Top-right button |
| **Tablet** (768-1023px) | Mobile menu | Inside menu |
| **Mobile** (<768px) | Mobile menu | Inside menu |

---

## 🎯 Summary

**What Sign Out Does:**
- ✅ Clears your name and email
- ✅ Shows the sign-in modal
- ✅ Lets you enter new information
- ✅ Updates the UI immediately

**What Sign In Does:**
- ✅ Saves your name and email
- ✅ Shows your name in navigation
- ✅ Associates workflows with you
- ✅ Enables platform features

**Perfect for:**
- ✅ Multiple users on same device
- ✅ Correcting typos
- ✅ Testing different scenarios
- ✅ Privacy (clear your data)
- ✅ Demo and presentations

---

## 🚀 Ready to Test!

**URL:** http://localhost:3000

**First Step:** Hard refresh your browser!

**Look For:**
1. Modal appears (if first visit)
2. Your name in top-right (after sign in)
3. Red "Sign Out" button
4. Mobile menu with user info

**Everything is working!** ✨

