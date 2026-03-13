# 📁 Project Structure Guide

## Overview

The WeWake Agent Builder now generates a clean, organized project structure that follows best practices for Python projects. This structure ensures proper separation of concerns, maintainability, and scalability.

## 📂 File Structure

```
project_root/
├── agents/
│   └── agent.py          # Main agent file
├── tools/
│   └── tools.py          # All custom and marketplace tools
├── requirements.txt      # Python dependencies
├── .env                 # Environment variables
└── iam.json            # AWS IAM permissions
```

## 📄 File Descriptions

### 🎯 `agents/agent.py`
The main entry point for your agent. This file:
- Imports all selected tools from `tools/tools.py`
- Initializes the agent with proper configuration
- Sets up the system prompt
- Provides the main execution logic

**Example:**
```python
from strands import Agent, tool
from tools.tools import http_request, shell, file_write, my_custom_tool

# Initialize the agent with selected tools
agent = Agent(
    name="MyAgent",
    tools=[http_request, shell, file_write, my_custom_tool],
    system_prompt="""You are a helpful AI assistant with access to various tools.
    
Available tools:
- http_request
- shell
- file_write
- my_custom_tool

Use the appropriate tools to help users with their requests."""
)

if __name__ == "__main__":
    # Start the agent
    agent.run()
```

### 🛠️ `tools/tools.py`
Contains all custom and marketplace tools. This file:
- Houses all custom tools created by the user
- Includes marketplace tools as placeholders
- Maintains proper imports and dependencies
- Organizes tools by type (custom vs marketplace)

**Example:**
```python
# Custom Tools
# This file contains all custom tools created by the user

from strands import tool

@tool
def my_custom_tool(param1: str, param2: int) -> str:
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

# Marketplace Tools
# These tools are imported from the marketplace

# Marketplace Tool: Sample Marketplace Tool
# This tool is imported from the marketplace
# Environment variables: API_KEY, BASE_URL

@tool
def sample_marketplace_tool():
    """A sample tool from the marketplace"""
    # This is a placeholder for marketplace tool
    # The actual implementation would be imported from the marketplace
    return "Marketplace tool placeholder"
```

### 📦 `requirements.txt`
Lists all Python dependencies required for the project. The builder automatically:
- Includes base dependencies (strands-agents-sdk, boto3, requests)
- Detects additional dependencies from custom tools
- Removes duplicates
- Specifies version constraints

**Example:**
```
strands-agents-sdk>=1.0.0
boto3>=1.34.0
requests>=2.31.0
python-dotenv>=1.0.0
pandas>=2.0.0
numpy>=1.24.0
```

### 🔐 `.env`
Contains all environment variables for the project. This includes:
- Global environment variables
- Custom tool environment variables
- Marketplace tool environment variables
- AWS credentials and configuration

**Example:**
```
BYPASS_TOOL_CONSENT=true
STRANDS_TOOL_CONSOLE_MODE=enabled
API_KEY=your_api_key_here
BASE_URL=https://api.example.com
WEATHER_API_KEY=your_weather_api_key
```

### 🔑 `iam.json`
Defines AWS IAM permissions required for the agent. This includes:
- S3 access for file operations
- Lambda invocation permissions
- Bedrock model access
- DynamoDB permissions for memory

**Example:**
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "s3:GetObject",
        "s3:PutObject",
        "s3:ListBucket",
        "lambda:InvokeFunction",
        "bedrock:InvokeModel"
      ],
      "Resource": "*"
    }
  ]
}
```

## 🔧 Tool Integration

### Strands Tools
Pre-built tools are automatically included in the tools list:
```python
tools=[http_request, shell, file_write, editor, file_read, use_aws, calculator, generate_image_stability, nova_reels]
```

### Custom Tools
Custom tools are added to the tools list with proper naming:
```python
# Custom tool: my_custom_tool
tools=[http_request, shell, my_custom_tool]
```

### Marketplace Tools
Marketplace tools are added as placeholders:
```python
# Marketplace tool: sample_marketplace_tool
tools=[http_request, shell, sample_marketplace_tool]
```

## 🚀 Usage

### 1. Generate Project
1. Complete the Agent Builder configuration
2. Go to the Debug tab to preview generated files
3. Download or copy the generated code

### 2. Setup Environment
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your actual values
```

### 3. Run Agent
```bash
# Run the agent
python agents/agent.py
```

## 🔄 Code Generation Logic

### Tool Selection
The builder automatically:
1. **Filters selected tools** by type (Strands, Custom, Marketplace)
2. **Generates proper imports** for each tool type
3. **Creates tool list** with correct naming conventions
4. **Handles dependencies** based on tool usage

### Environment Variables
The builder:
1. **Collects global variables** from the configuration
2. **Extracts tool-specific variables** from custom tools
3. **Includes marketplace variables** with placeholders
4. **Generates .env file** with all variables

### Dependencies
The builder:
1. **Includes base dependencies** (strands-agents-sdk, boto3, requests)
2. **Scans custom tool code** for additional imports
3. **Adds detected dependencies** (pandas, numpy, openai, etc.)
4. **Removes duplicates** and maintains version constraints

## 🎯 Best Practices

### File Organization
- **Keep tools separate**: All tools in `tools/tools.py`
- **Maintain clean imports**: Use proper import statements
- **Organize by type**: Custom tools first, then marketplace tools
- **Add comments**: Document tool purposes and dependencies

### Environment Variables
- **Use descriptive names**: `API_KEY` instead of `KEY`
- **Set default values**: Provide fallback values where appropriate
- **Use placeholders**: For sensitive data in marketplace tools
- **Document variables**: Add comments explaining each variable

### Dependencies
- **Specify versions**: Use version constraints (>=, ==, ~=)
- **Minimize dependencies**: Only include what's actually needed
- **Update regularly**: Keep dependencies up to date
- **Test compatibility**: Ensure all dependencies work together

### Security
- **Never commit .env**: Add .env to .gitignore
- **Use IAM roles**: Follow principle of least privilege
- **Validate inputs**: Sanitize user inputs in custom tools
- **Handle errors**: Implement proper error handling

## 🔧 Customization

### Adding New Tools
1. **Create tool in Builder**: Use the custom tools interface
2. **Add to tools.py**: Tool is automatically added to the file
3. **Update agent.py**: Tool is automatically included in imports
4. **Configure variables**: Set up any required environment variables

### Modifying Structure
The generated structure is designed to be:
- **Modular**: Easy to add/remove components
- **Scalable**: Can handle many tools and configurations
- **Maintainable**: Clear separation of concerns
- **Extensible**: Easy to add new features

## 🐛 Debugging

### Common Issues
1. **Import errors**: Check that all tools are properly imported
2. **Missing dependencies**: Verify requirements.txt includes all needed packages
3. **Environment variables**: Ensure .env file has all required variables
4. **IAM permissions**: Check that iam.json includes necessary permissions

### Debug Tab
Use the Debug tab in the Agent Builder to:
- **Preview generated code**: See exactly what will be generated
- **Check file structure**: Verify the organization is correct
- **Validate configuration**: Ensure all settings are properly applied
- **Test imports**: Verify tool imports are working correctly

---

**Ready to build organized, maintainable AI agents!** 🚀

For more information, check out the [Enhanced Tool System Guide](./ENHANCED_TOOL_SYSTEM_GUIDE.md) and the [Agent Builder Specification](../AGENT_BUILDER_SPEC%20copy.md).
