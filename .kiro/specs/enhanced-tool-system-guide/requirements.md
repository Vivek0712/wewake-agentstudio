# 🛠️ Enhanced Tool System Guide

## Overview

The WeWake Agent Builder now features a comprehensive **Three-Section Tool System** that provides complete flexibility for tool management:

1. **🔧 Strands Tools** - Pre-built tools from the Strands Agents SDK
2. **🛠️ Custom Tools** - User-created tools with two formats
3. **🏪 Marketplace Tools** - Community tools from the marketplace

## 🔧 Strands Tools

### What are Strands Tools?
Pre-built, tested, and optimized tools that come with the Strands Agents SDK. These tools are ready to use out-of-the-box and cover common use cases.

### Features
- **Zero Configuration**: Most tools work immediately
- **Optimized Performance**: Tested and optimized for production
- **Automatic Updates**: Get updates when the SDK is updated
- **Documentation**: Comprehensive documentation and examples

### Available Categories
- **File Operations**: Read, write, and manipulate files
- **Web Scraping**: Extract data from websites
- **API Integration**: Connect to external services
- **Data Processing**: Transform and analyze data
- **System Operations**: Execute system commands

## 🛠️ Custom Tools

### Two Custom Tool Formats

#### 1. @tool Decorator Format
The simplest way to create custom tools using Python decorators.

```python
from strands import tool

@tool
def my_tool(param1: str, param2: int) -> str:
    """
    Description of what my tool does.
    
    Args:
        param1: Description of first parameter
        param2: Description of second parameter
        
    Returns:
        Description of what is returned
    """
    # Your implementation here
    return f"Result: {param1}, {param2}"
```

**Features:**
- Simple and intuitive syntax
- Automatic parameter validation
- Built-in documentation support
- Type hints for better IDE support

#### 2. Tool Spec Format
Advanced format for complex tools with detailed schemas.

```python
from strands.types.tools import ToolResult, ToolUse
from typing import Any

TOOL_SPEC = {
    "name": "my_tool",
    "description": "Description of what this tool does",
    "inputSchema": {
        "json": {
            "type": "object",
            "properties": {
                "param1": {
                    "type": "string",
                    "description": "Description of first parameter"
                },
                "param2": {
                    "type": "integer",
                    "description": "Description of second parameter",
                    "default": 2
                }
            },
            "required": ["param1"]
        }
    }
}

# Function name must match tool name
def my_tool(tool: ToolUse, **kwargs: Any) -> ToolResult:
    tool_use_id = tool["toolUseId"]
    param1 = tool["input"].get("param1")
    param2 = tool["input"].get("param2", 2)
    
    # Tool implementation
    result = f"Result: {param1}, {param2}"
    
    return {
        "toolUseId": tool_use_id,
        "status": "success",
        "content": [{"text": result}]
    }
```

**Features:**
- Detailed input validation schemas
- Default values for parameters
- Complex data structures
- Fine-grained control over tool behavior

### Creating Custom Tools

#### Step 1: Choose Tool Type
1. Go to the **🛠️ Custom Tools** tab
2. Click **"Add @tool Decorator"** for simple tools
3. Click **"Add Tool Spec"** for advanced tools

#### Step 2: Configure Tool
- **Tool Name**: Descriptive name for your tool
- **Description**: Explain what your tool does
- **Code**: Write your Python code in the Monaco editor

#### Step 3: Environment Variables
- Add environment variables your tool needs
- Configure placeholder settings for marketplace exports
- Set default values and descriptions

#### Step 4: Marketplace Publishing (Optional)
- Enable publishing to make your tool available to others
- Tools with placeholders will use `{{VARIABLE_NAME}}` format

## 🏪 Marketplace Tools

### What are Marketplace Tools?
Community-contributed tools that you can import and use in your agents. These tools are created by other developers and shared through the marketplace.

### Features
- **Community-Driven**: Tools created by the community
- **Pre-tested**: Tools are reviewed and tested
- **Environment Variables**: Always use placeholders for security
- **Easy Import**: One-click import from marketplace

### Importing Marketplace Tools

#### Step 1: Search Marketplace
1. Go to the **🏪 Marketplace Tools** tab
2. Click **"Search Marketplace"**
3. Enter search terms to find tools

#### Step 2: Import Tool
1. Browse available tools
2. Click **"Import"** on desired tools
3. Configure environment variables if needed

#### Step 3: Configure Environment Variables
- Environment variables are automatically set to use placeholders
- This ensures sensitive data isn't exposed
- Configure values for your specific environment

### Marketplace Tool Security
- **Placeholder Protection**: Environment variables always use placeholders
- **No Code Access**: You can't see the source code of marketplace tools
- **Version Control**: Tools are versioned and can be updated
- **Community Reviews**: Tools are reviewed by the community

## 🔧 Environment Variables

### Global Environment Variables
Configure environment variables that affect multiple tools:

- **BYPASS_TOOL_CONSENT**: Bypass consent for tool invocation
- **STRANDS_TOOL_CONSOLE_MODE**: Enable console mode for debugging
- **LOG_LEVEL**: Set logging level for all tools

### Tool-Specific Environment Variables
Each tool can have its own environment variables:

#### Adding Variables
1. Click **"Add Variable"** in the tool configuration
2. Enter variable name (e.g., `API_KEY`)
3. Enter default value
4. Optionally enable placeholder for marketplace exports

#### Using Variables in Code
```python
import os

@tool
def api_tool():
    """Tool that uses environment variables"""
    api_key = os.getenv('API_KEY', 'default_value')
    # Use api_key in your tool logic
    return f"Using API key: {api_key}"
```

#### Placeholder System
- **For Custom Tools**: Choose whether to use placeholders
- **For Marketplace Tools**: Always use placeholders for security
- **Placeholder Format**: `{{VARIABLE_NAME}}` in generated code

## 📋 Tool Management

### Selecting Tools
- Click the checkbox next to any tool to select it
- Selected tools will be included in your agent
- You can select tools from all three sections

### Configuring Tools
- Click **"Configure"** to open tool settings
- Set environment variables
- Configure tool-specific settings
- Preview generated code

### Deleting Tools
- Click the **🗑️** button to remove tools
- Custom and marketplace tools can be deleted
- Strands tools cannot be deleted (only deselected)

## 🎯 Best Practices

### Custom Tool Development

#### Code Quality
- Write clear, well-documented code
- Use type hints for better IDE support
- Handle errors gracefully
- Return meaningful results

#### Security
- Never hardcode sensitive information
- Use environment variables for all configuration
- Validate input parameters
- Sanitize user-provided data

#### Documentation
- Write clear docstrings
- Include usage examples
- Document any special requirements
- Explain parameter types and return values

### Environment Variables
- Use descriptive variable names
- Set appropriate default values
- Use placeholders for sensitive data
- Document variable purposes

### Marketplace Tools
- Review tool descriptions before importing
- Configure environment variables properly
- Test tools in a safe environment first
- Report issues to the community

## 🔄 Tool Lifecycle

### Development
1. **Create**: Write your custom tool
2. **Test**: Test locally with sample data
3. **Configure**: Set up environment variables
4. **Deploy**: Use in your agent

### Publishing (Optional)
1. **Enable Publishing**: Check marketplace publishing option
2. **Review**: Ensure code is clean and documented
3. **Submit**: Submit to marketplace for review
4. **Share**: Make available to the community

### Importing
1. **Search**: Find tools in the marketplace
2. **Review**: Read descriptions and requirements
3. **Import**: Add to your project
4. **Configure**: Set up environment variables
5. **Test**: Verify functionality

## 🚀 Advanced Features

### Code Generation
- **Auto-generate with Env Vars**: Automatically include environment variables in code
- **Template System**: Use predefined templates for common patterns
- **Syntax Highlighting**: Full Python syntax support in Monaco editor

### Integration
- **Agent Builder**: Seamless integration with agent creation
- **Code Generation**: Automatic code generation for agents
- **Deployment**: Tools are included in agent deployments

### Future Enhancements
- **Tool Testing**: Built-in testing framework
- **Version Control**: Track tool changes
- **Dependency Management**: Handle Python package dependencies
- **Advanced Search**: Filter tools by category, rating, etc.

---

**Ready to build powerful AI agents with comprehensive tool support!** 🚀

For more information, check out the [Agent Builder Specification](../AGENT_BUILDER_SPEC%20copy.md) and the [Strands Agents SDK documentation](https://docs.strands.ai/).
