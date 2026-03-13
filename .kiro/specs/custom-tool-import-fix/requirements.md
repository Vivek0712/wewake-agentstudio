# Custom Tool Import Fix - Complete

## Problem

### Issue 1: Custom Tool ID in strands_tools Import
**Symptom**: Custom tool IDs like `custom_1763491137510` appeared in `from strands_tools import ...`

**Root Cause**: Custom tools have IDs that can be in the `selectedTools` array, but the backend wasn't filtering them out from Strands tools.

**Fix**: Added filtering to exclude any tool ID starting with `"custom_"` from Strands tools imports.

### Issue 2: Wrong Import Name for Custom Tools
**Symptom**: Import error `cannot import name 'testoool' from 'tools.tools'`

**Root Cause**: The import was using the tool's **display name** (`tool.name`), but the actual function name in the code was different (e.g., `test_tool`).

**Example**:
- Tool name: `"testoool"` (display name)
- Actual function in code: `def test_tool(...)`
- Generated import: `from tools.tools import testoool` ❌
- Should be: `from tools.tools import test_tool` ✅

**Fix**: Extract the actual function name from the tool code using regex pattern matching.

## Solution

### Backend Fixes

**File**: `backend/src/codegen/templates/agent_template.py`

1. **Added `_extract_function_name_from_code()` helper**:
   ```python
   def _extract_function_name_from_code(code: str, fallback_name: str = 'custom_tool') -> str:
       """Extract the actual function name from tool code"""
       if not code:
           return fallback_name
       
       # Look for function definition after @tool decorator
       # Pattern: @tool\ndef function_name(...)
       pattern = r'(?:@tool\s*\n)?def\s+(\w+)\s*\('
       match = re.search(pattern, code)
       
       if match:
           return match.group(1)
       
       # Fallback to the provided name (sanitized)
       return fallback_name.replace(' ', '_').lower()
   ```

2. **Updated `_generate_imports()`**:
   - Extract actual function names from custom tool code
   - Filter out custom tool IDs (starting with "custom_") from Strands tools
   - Use extracted function names for imports

3. **Updated `_generate_tools_list()`**:
   - Extract actual function names from code
   - Add `mcp_tools` to tools list when MCP is enabled
   - Use extracted function names instead of display names

### Frontend Fixes

**File**: `frontend/src/utils/projectGenerator.js`

1. **Added `extractFunctionName()` helper**:
   ```javascript
   const extractFunctionName = (code, fallbackName) => {
     if (!code) return fallbackName.replace(/\s+/g, '_').toLowerCase();
     
     // Look for function definition after @tool decorator
     const pattern = /(?:@tool\s*\n)?def\s+(\w+)\s*\(/;
     const match = code.match(pattern);
     
     if (match && match[1]) {
       return match[1];
     }
     
     return fallbackName.replace(/\s+/g, '_').toLowerCase();
   };
   ```

2. **Updated tool name extraction**:
   - Extract actual function names from code instead of using display names
   - Filter out custom tool IDs from Strands tools

3. **Added MCP tools to tools list**:
   - Include `mcp_tools` when MCP is enabled

## How It Works

### Function Name Extraction

The regex pattern `(?:@tool\s*\n)?def\s+(\w+)\s*\(` matches:
- `@tool\ndef function_name(` - function after @tool decorator
- `def function_name(` - function without decorator
- Captures the actual function name

### Example

**Custom Tool**:
- Display name: `"testoool"`
- Code:
  ```python
  @tool
  def test_tool(param1: str) -> str:
      return "test"
  ```

**Generated Code**:
```python
# agent.py
from tools.tools import test_tool  # ✅ Uses actual function name, not display name

def create_agent(tools=None):
    agent_tools = [file_read, file_write, shell, test_tool, mcp_tools]  # ✅ Includes MCP tools
    # ...
```

```python
# tools/tools.py
@tool
def test_tool(param1: str) -> str:  # ✅ Matches the import
    return "test"
```

## Testing

### Regex Pattern Test
```python
code1 = '@tool\ndef test_tool(param1: str) -> str:\n    return "test"'
code2 = 'def testoool():\n    return "test"'
code3 = '@tool\ndef my_custom_function():\n    pass'

# All correctly extract: test_tool, testoool, my_custom_function ✅
```

## Files Modified

1. **Backend**:
   - `backend/src/codegen/templates/agent_template.py` - Function extraction + MCP tools

2. **Frontend**:
   - `frontend/src/utils/projectGenerator.js` - Function extraction + MCP tools + ID filtering

## Result

✅ Custom tools are imported using their actual function names from code  
✅ Custom tool IDs are filtered out from Strands tools  
✅ MCP tools are included in the agent's tools list  
✅ Imports match the actual function definitions in tools.py  
✅ No more ImportError for custom tools  

