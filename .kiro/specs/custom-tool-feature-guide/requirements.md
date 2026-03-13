# 🛠️ Custom Tool Feature Guide

## Overview

The WeWake Agent Builder now includes a powerful **Custom Tool** feature that allows you to create your own Python tools with an in-line Monaco code editor. This feature enables you to extend your AI agents with custom functionality without leaving the builder interface.

## Features

### ✨ Key Capabilities

- **In-line Monaco Editor**: Full-featured code editor with syntax highlighting, autocomplete, and error detection
- **Environment Variables**: Configure custom environment variables for your tools
- **Marketplace Publishing**: Option to publish tools to the community marketplace
- **Real-time Preview**: See your tool code as you type
- **Template Generation**: Auto-generate code with environment variable integration

### 🎯 Use Cases

- **API Integrations**: Create tools to interact with external APIs
- **Data Processing**: Build custom data transformation tools
- **File Operations**: Create tools for file manipulation and analysis
- **Custom Calculations**: Implement business logic and calculations
- **Web Scraping**: Build tools for data extraction from websites

## How to Use

### 1. Accessing the Custom Tools Tab

1. Navigate to the **Agent Builder**
2. Go to the **Tools & Capabilities** step
3. Click on the **🛠️ Custom Tools** tab
4. Click **"Add Custom Tool"** to create a new tool

### 2. Creating a Custom Tool

#### Basic Setup
- **Tool Name**: Give your tool a descriptive name
- **Description**: Explain what your tool does
- **Code**: Write your Python tool code in the Monaco editor

#### Code Template
```python
@tool
def custom_tool():
    """Custom tool description"""
    # Your custom tool code here
    return "Hello from custom tool!"
```

### 3. Environment Variables

#### Adding Environment Variables
1. Click **"Add Variable"** in the Environment Variables section
2. Enter the variable name (e.g., `API_KEY`)
3. Enter the default value
4. Optionally check "Use placeholder for marketplace exports"

#### Using Environment Variables in Code
```python
import os

@tool
def api_tool():
    """Tool that uses environment variables"""
    api_key = os.getenv('API_KEY', 'default_value')
    # Use api_key in your tool logic
    return f"Using API key: {api_key}"
```

### 4. Advanced Features

#### Marketplace Publishing
- Check **"Allow tool to be made available in marketplace separately"** to make your tool available to other users
- Tools with placeholders will use `{{VARIABLE_NAME}}` format for marketplace exports

#### Code Generation
- Click **"Generate with Env Vars"** to automatically generate code with environment variable integration
- This creates a template that includes all your configured environment variables

## Code Examples

### Example 1: Simple Calculator Tool
```python
@tool
def calculate(operation: str, a: float, b: float):
    """Perform basic mathematical operations"""
    if operation == 'add':
        return a + b
    elif operation == 'subtract':
        return a - b
    elif operation == 'multiply':
        return a * b
    elif operation == 'divide':
        return a / b if b != 0 else "Error: Division by zero"
    else:
        return "Error: Invalid operation"
```

### Example 2: API Integration Tool
```python
import os
import requests

@tool
def weather_tool(city: str):
    """Get weather information for a city"""
    api_key = os.getenv('WEATHER_API_KEY', '')
    if not api_key:
        return "Error: Weather API key not configured"
    
    url = f"http://api.weatherapi.com/v1/current.json?key={api_key}&q={city}"
    try:
        response = requests.get(url)
        data = response.json()
        return f"Weather in {city}: {data['current']['temp_c']}°C"
    except Exception as e:
        return f"Error fetching weather: {str(e)}"
```

### Example 3: File Processing Tool
```python
import os
import json

@tool
def process_json_file(file_path: str):
    """Process and analyze a JSON file"""
    if not os.path.exists(file_path):
        return "Error: File not found"
    
    try:
        with open(file_path, 'r') as f:
            data = json.load(f)
        
        # Analyze the data
        if isinstance(data, list):
            return f"JSON file contains {len(data)} items"
        elif isinstance(data, dict):
            return f"JSON file contains {len(data)} keys: {list(data.keys())}"
        else:
            return "JSON file contains a single value"
    except Exception as e:
        return f"Error processing file: {str(e)}"
```

## Best Practices

### 🏗️ Code Structure
- Always include a descriptive docstring
- Use type hints for parameters when possible
- Handle errors gracefully with try-catch blocks
- Return meaningful results

### 🔧 Environment Variables
- Use descriptive variable names (e.g., `API_KEY`, `DATABASE_URL`)
- Set appropriate default values
- Use placeholders for sensitive information in marketplace exports

### 📝 Documentation
- Write clear descriptions for your tools
- Include usage examples in docstrings
- Document any special requirements or dependencies

### 🔒 Security
- Never hardcode sensitive information like API keys
- Use environment variables for all configuration
- Validate input parameters
- Sanitize any user-provided data

## Troubleshooting

### Common Issues

#### Code Not Saving
- Make sure you click outside the editor or press Ctrl+S
- Check that the tool name and description are filled in

#### Environment Variables Not Working
- Verify variable names match exactly (case-sensitive)
- Check that the variable is properly referenced in your code
- Ensure the variable is added to the environment variables section

#### Syntax Errors
- Use the Monaco editor's built-in error detection
- Check for proper Python syntax
- Verify all parentheses and brackets are properly closed

### Getting Help

If you encounter issues:
1. Check the browser console for JavaScript errors
2. Verify your Python code syntax
3. Test your tool with simple inputs first
4. Review the environment variable configuration

## Integration with Agent Builder

### Tool Selection
- Custom tools appear in the **Custom Tools** tab
- Select tools by clicking the checkbox
- Configure tools by clicking the **"Configure"** button

### Agent Generation
- Custom tools are automatically included in generated agent code
- Environment variables are added to the `.env` file
- Tools are properly integrated with the Strands Agents SDK

### Deployment
- Custom tools are deployed with your agent
- Environment variables are configured in the deployment environment
- Tools are available for use by your deployed agent

## Future Enhancements

### Planned Features
- **Tool Testing**: Built-in testing framework for custom tools
- **Version Control**: Track changes to custom tools
- **Import/Export**: Share tools between projects
- **Advanced Templates**: More sophisticated code templates
- **Dependency Management**: Handle Python package dependencies

### Community Features
- **Tool Marketplace**: Browse and install community tools
- **Tool Ratings**: Rate and review community tools
- **Tool Categories**: Organize tools by category and use case
- **Collaboration**: Work together on tool development

---

**Ready to build amazing custom tools!** 🚀

For more information, check out the [Agent Builder Specification](../AGENT_BUILDER_SPEC%20copy.md) and the [Strands Agents SDK documentation](https://docs.strands.ai/).
