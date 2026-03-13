# Browser Console Test for Download Issue

## How to Debug

### Step 1: Open Browser Console
- **Mac**: Press `Cmd + Option + I`
- **Windows**: Press `F12` or `Ctrl + Shift + I`
- Click on the **Console** tab

### Step 2: Run This Test
Copy and paste this code into the console and press Enter:

```javascript
// Test download API directly from browser
(async () => {
  const workflowId = 'ef26e376-825d-425b-b4dc-07f374314d05';
  const userId = 'a3ba7d14-4e42-4196-a35a-7c81a69c9a49';
  const apiUrl = process.env.REACT_APP_API_URL || 'http://localhost:5001/api';
  
  const url = `${apiUrl}/agents/workflows/${workflowId}/export?user_id=${userId}`;
  
  console.log('🧪 Testing download...');
  console.log('URL:', url);
  console.log('API URL:', apiUrl);
  
  try {
    const response = await fetch(url, {
      method: 'GET',
      headers: {
        'Content-Type': 'application/json',
      },
    });
    
    console.log('✅ Response received');
    console.log('Status:', response.status);
    console.log('OK:', response.ok);
    console.log('Content-Type:', response.headers.get('content-type'));
    
    if (!response.ok) {
      console.error('❌ Response not OK');
      try {
        const errorData = await response.json();
        console.error('Error data:', errorData);
      } catch (e) {
        console.error('Could not parse error as JSON:', e);
        const text = await response.text();
        console.error('Error text:', text.substring(0, 200));
      }
      return;
    }
    
    const blob = await response.blob();
    console.log('✅ Got blob:', blob.size, 'bytes');
    
    // Try to download it
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = 'test_download.zip';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    
    console.log('✅ Download initiated!');
    console.log('If a ZIP file downloaded, the API is working correctly.');
    console.log('The issue is likely browser cache - try Cmd+Shift+R to hard refresh.');
    
  } catch (error) {
    console.error('❌ Error:', error);
    console.error('Error message:', error.message);
    console.error('Error stack:', error.stack);
  }
})();
```

### Step 3: Check the Output

Look for:
- ✅ If it says "Download initiated!" and a file downloads → **API is working, browser needs refresh**
- ❌ If you see "Response not OK" → Copy the error message and share it
- ❌ If you see "Error:" → Copy the error message and share it

### Step 4: If Test Works But Button Doesn't

This means your browser has cached the OLD code. Do this:

1. **Hard Refresh**: Press `Cmd + Shift + R` (Mac) or `Ctrl + Shift + F5` (Windows)
2. **Or Clear Cache**:
   - Open DevTools
   - Right-click the refresh button
   - Select "Empty Cache and Hard Reload"

### Alternative: Test Direct Download

Open this URL directly in your browser:
```
http://localhost:5001/api/agents/workflows/ef26e376-825d-425b-b4dc-07f374314d05/export?user_id=a3ba7d14-4e42-4196-a35a-7c81a69c9a49
```

If this downloads a ZIP file, the backend is working and you just need to refresh your browser.

## Common Issues

### Issue 1: "REACT_APP_API_URL is undefined"
**Solution**: The URL is correct, just continue. It will fall back to the default.

### Issue 2: "Network error" or "Failed to fetch"
**Solution**: 
- Check if backend is running: `curl http://localhost:5001/api/health`
- Backend might have crashed - restart it

### Issue 3: "Status: 404"
**Solution**: The workflow ID might be wrong. Check the actual workflow ID you're trying to download.

### Issue 4: "Status: 400" with error message
**Solution**: Share the error message - it will tell us what's wrong.

## What to Share

After running the console test, share:
1. All console output (especially any errors)
2. Whether a file downloaded
3. The status code if it's not 200

This will help me identify the exact issue!

