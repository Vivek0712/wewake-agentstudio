# Quick Fix Instructions - Download Code Consistency

## The Problem
You're seeing default values in downloaded code instead of your actual configuration.

## Why This Happens
The frontend was updated to save `agent_builder_state`, but your existing agent was saved with the OLD code that didn't save this field. So when you download, the backend finds an empty `agent_builder_state` and uses defaults.

## The Fix (3 Steps)

### Step 1: Hard Refresh Browser
Press **Cmd+Shift+R** (Mac) or **Ctrl+Shift+R** (Windows) to reload the page and get the NEW frontend code.

### Step 2: Re-save Your Agent
1. Open your agent "fgdfdf" in Agent Builder
2. Make any small change (or don't change anything)
3. Click **"Save as Draft"** or **"Publish"**

This saves your configuration to `agent_builder_state` with the new frontend code.

### Step 3: Download Again
Now click **"Download Code"** - it will have your actual configuration!

## Verification

After following these steps, your downloaded code should show:
```python
# Model Configuration Constants
MODEL_ID = "amazon.nova-lite-v1:0"  # Your selected model
MODEL_REGION = "us-east-1"
MODEL_TEMPERATURE = 0.2  # Your temperature
MODEL_MAX_TOKENS = 2048  # Your max tokens
MODEL_TOP_P = 0.9  # Your top_p
MODEL_STREAMING = False  # Your streaming setting
```

NOT the defaults:
```python
# OLD (defaults)
MODEL_ID = "us.anthropic.claude-3-7-sonnet-20250219-v1:0"
MODEL_TEMPERATURE = 0.3
MODEL_MAX_TOKENS = 4096
```

## Why This Works

### Before (Old Code)
```
Save Agent → Only saves to configuration.agents
Download → Reads from agent_builder_state (empty) → Uses defaults ❌
```

### After (New Code)
```
Save Agent → Saves to BOTH configuration.agents AND agent_builder_state
Download → Reads from agent_builder_state (populated) → Uses your config ✅
```

## Troubleshooting

### Still seeing defaults?
1. Check browser console for errors
2. Verify you hard refreshed (Cmd+Shift+R)
3. Make sure you clicked "Save as Draft" AFTER refreshing
4. Clear browser cache if needed

### Want to verify without saving?
The **Debug Window** always shows correct code from your current configuration. If Debug Window is correct but Download is wrong, you need to save again.

## Technical Details

The fix updates these files:
- **Frontend**: `AgentBuilder.js` - Now saves to `agent_builder_state`
- **Backend**: `agent_service.py` - Prioritizes `agent_builder_state`
- **Backend**: `codegen/config/schema.py` - Normalizes camelCase fields

For more details, see `DOWNLOAD_CODE_CONSISTENCY_FIX.md`.

