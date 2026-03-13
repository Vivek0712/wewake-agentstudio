# Agent Builder UI - Complete Detailed Specification

## Overview
The Agent Builder is a multi-step wizard with **8 steps** that guides users through creating an AI agent configuration. Each step has specific fields, options, ranges, and validation rules.

---

## Step 1: Agent Identity

### Purpose
Define the agent's basic identity, purpose, and visual representation.

### Fields & Options

#### 1. Agent Name
- **Type**: Text Input (Required)
- **Placeholder**: "e.g., CustomerBot, DataAnalyzer, CodeHelper"
- **Validation**: Required, must be non-empty after trimming
- **Hint**: "Choose a memorable name that reflects your agent's purpose"

#### 2. Avatar
- **Type**: Select Dropdown (Optional)
- **Options**:
  - 🤖 Robot
  - 👨‍💼 Professional
  - 👩‍💼 Professional Woman
  - 🧠 Brain
  - ⚡ Lightning
  - 🎯 Target
  - 🚀 Rocket
  - 💎 Diamond
  - 🔥 Fire
  - ✨ Sparkles
- **Hint**: "Visual representation for your agent"

#### 3. Description
- **Type**: TextArea (Required)
- **Rows**: 3
- **Placeholder**: "Describe what your agent does and how it helps users..."
- **Validation**: Required, must be non-empty after trimming
- **Hint**: "A clear description helps others understand your agent's capabilities"

#### 4. Primary Use Case
- **Type**: Select Dropdown (Required)
- **Options**:
  - Customer Support
  - Data Analysis
  - Content Creation
  - Research Assistant
  - Sales Assistant
  - Code Assistant
  - Personal Assistant
  - Education & Training
  - Finance & Accounting
  - Healthcare
  - Legal
  - Marketing
  - Custom Use Case
- **Hint**: "This helps optimize the agent's configuration and suggests relevant tools"

### Preview Section
- Shows agent avatar, name, description, and use case badge when name is provided

### Validation
- **Required Fields**: Name, Description
- **Error Display**: Shows red error box with specific field errors

---

## Step 2: Model Provider

### Purpose
Select and configure the AI model that powers the agent.

### Fields & Options

#### 1. Model Selection
- **Type**: Radio Button Selection (Required)
- **Available Models** (Bedrock):
  - **Claude 4 Sonnet** (`us.anthropic.claude-3-7-sonnet-20250219-v1:0`)
    - Provider: Anthropic
    - Max Tokens: 4096
    - Default Temperature: 0.7
    - Features: reasoning, coding, multimodal
  
  - **Claude 3.5 Sonnet** (`anthropic.claude-3-5-sonnet-20241022-v1:0`)
    - Provider: Anthropic
    - Max Tokens: 4096
    - Default Temperature: 0.7
    - Features: reasoning, coding
  
  - **Claude 3 Haiku** (`anthropic.claude-3-haiku-20240307-v1:0`)
    - Provider: Anthropic
    - Max Tokens: 4096
    - Default Temperature: 0.7
    - Features: fast, cost-effective
  
  - **Amazon Nova Premier** (`us.amazon.nova-premier-v1:0`)
    - Provider: Amazon
    - Max Tokens: 8192
    - Default Temperature: 0.7
    - Features: reasoning, coding, multimodal
  
  - **Amazon Nova Sonnet** (`us.amazon.nova-sonnet-v1:0`)
    - Provider: Amazon
    - Max Tokens: 4096
    - Default Temperature: 0.7
    - Features: reasoning, coding
  
  - **Llama 3.2 90B** (`us.meta.llama3-2-90b-instruct-v1:0`)
    - Provider: Meta
    - Max Tokens: 4096
    - Default Temperature: 0.7
    - Features: reasoning, coding
  
  - **Llama 3.2 70B** (`us.meta.llama3-2-70b-instruct-v1:0`)
    - Provider: Meta
    - Max Tokens: 4096
    - Default Temperature: 0.7
    - Features: reasoning, coding

#### 2. Model ID
- **Type**: Text Input (Required)
- **Default**: Auto-filled based on selected model
- **Placeholder**: "us.anthropic.claude-3-7-sonnet-20250219-v1:0"
- **Validation**: Required

#### 3. Temperature
- **Type**: Range Slider
- **Range**: 0.0 to 1.0
- **Step**: 0.1
- **Default**: 0.7
- **Display**: Shows current value
- **Labels**: "Deterministic (0)" to "Creative (1)"
- **Hint**: "Controls randomness in responses. Lower values = more focused, higher values = more creative."

#### 4. Top P
- **Type**: Range Slider
- **Range**: 0.0 to 1.0
- **Step**: 0.1
- **Default**: 0.8
- **Display**: Shows current value
- **Labels**: "Focused (0)" to "Diverse (1)"
- **Hint**: "Controls diversity via nucleus sampling. Lower values = more focused responses."

#### 5. Max Tokens
- **Type**: Number Input
- **Min**: 1
- **Max**: Model-specific (varies by model, e.g., 4096 or 8192)
- **Default**: Model-specific (4096 or 8192)
- **Hint**: "Maximum tokens to generate (max: [model max])"

#### 6. Enable Streaming
- **Type**: Checkbox
- **Default**: true (checked)
- **Hint**: "Enable real-time response streaming for better user experience"

#### 7. AWS Region
- **Type**: Select Dropdown
- **Options**:
  - US West (Oregon) - us-west-2
  - US East (N. Virginia) - us-east-1
  - Europe (Ireland) - eu-west-1
  - Asia Pacific (Singapore) - ap-southeast-1
- **Default**: us-west-2
- **Hint**: "AWS region where Bedrock is available and configured."

#### 8. Stop Sequences (Optional)
- **Type**: Text Input
- **Placeholder**: "Enter sequences separated by commas (e.g., END, STOP, ###)"
- **Hint**: "Sequences that will stop generation when encountered."

### Validation
- **Required Fields**: Model Provider, Model ID
- **Error Display**: Shows red error box with specific field errors

---

## Step 3: Model Capabilities

### Purpose
Configure advanced model capabilities like guardrails, caching, and reasoning.

### Capabilities Available

#### 1. Content Guardrails 🛡️
- **Type**: Toggle (Checkbox)
- **Default**: Disabled
- **Configurable**: Yes
- **Configuration Options** (when enabled):
  - **Guardrail ID**: Text Input
    - Default: `us.guardrail.v1:0`
    - Placeholder: "us.guardrail.v1:0"
    - Required: Yes
  
  - **Guardrail Version**: Number Input
    - Min: 1
    - Max: 10
    - Default: 1
  
  - **Guardrail Trace Mode**: Select
    - Options: "Enabled", "Disabled", "Enabled Full"
    - Default: "Enabled"
  
  - **Processing Mode**: Select
    - Options: "Synchronous", "Asynchronous"
    - Default: "Synchronous"
  
  - **Redact Input**: Checkbox
    - Default: True (checked)
    - Hint: "Replace input with placeholder if guardrail triggers"
  
  - **Redact Output**: Checkbox
    - Default: False (unchecked)
    - Hint: "Replace output with placeholder if guardrail triggers"
  
  - **Input Redaction Message**: Text Input
    - Default: `[User input redacted.]`
    - Placeholder: "[User input redacted.]"
  
  - **Output Redaction Message**: Text Input
    - Default: `[Assistant output redacted.]`
    - Placeholder: "[Assistant output redacted.]"

#### 2. Prompt Caching ⚡
- **Type**: Toggle (Checkbox)
- **Default**: Disabled
- **Configurable**: No
- **Mode**: "default" (fixed)

#### 3. Tool Caching 🔧
- **Type**: Toggle (Checkbox)
- **Default**: Disabled
- **Configurable**: No
- **Mode**: "default" (fixed)

#### 4. Structured Reasoning 🧠
- **Type**: Toggle (Checkbox)
- **Default**: Disabled
- **Configurable**: Yes
- **Configuration Options** (when enabled):
  - **Reasoning Budget (tokens)**: Number Input
    - Min: 1024
    - Max: 8192
    - Default: 4096
    - Hint: "Maximum tokens for reasoning steps (1024-8192)"
  
  - **Reasoning Constraints** (Auto-applied when enabled):
    - **top_p**: Must be ≥ 0.95 (auto-adjusted if needed)
    - **temperature**: Must be exactly 1.0 (auto-adjusted if needed)
    - **max_tokens**: Must be > budgetTokens (auto-adjusted to budgetTokens + 1024 if needed)
    - **Warning Display**: Shows yellow warning box with "Apply Changes" button

### Validation
- **Required**: At least one capability must be enabled
- **Error Display**: Shows red error box if no capabilities enabled
- **Warning Display**: Shows yellow warning box for reasoning constraints

---

## Step 4: Tools

### Purpose
Select and configure tools that the agent can use.

### Tabs Available

#### Tab 1: Strands Tools 🔧
- **Source**: Pre-built tools from Strands Agents SDK
- **Search**: Text input to filter tools by name/description
- **Tool Selection**: Checkbox per tool
- **Tool Configuration**: "Configure" button per tool (if tool has config)
  - **Environment Variables**: Expandable section
    - Types: boolean, select, string, number
    - Placeholder checkbox for marketplace exports
  - **Configuration Fields**: Expandable section
    - Types: array, string
    - Required fields marked
    - "EDITED" badge for modified values

#### Tab 2: Custom Tools 🛠️
- **Add Buttons**:
  - "Add @tool Decorator" - Creates decorator-style tool
  - "Add Tool Spec" - Creates tool spec format tool
- **Tool Management**:
  - Edit tool code (Monaco Editor, Python syntax)
  - Edit tool name and description
  - Add/remove environment variables
  - Placeholder checkbox for each env var
  - Delete tool button
- **Tool Types**:
  - **@tool Decorator**: Standard decorator format
  - **Tool Spec**: Tool spec format with ToolUse/ToolResult

#### Tab 3: Marketplace Tools 🏪
- **Search Marketplace**: Button to show search interface
- **Search Input**: Text field for searching marketplace
- **Search Button**: Executes marketplace search
- **Tool Management**:
  - Edit environment variable values (names are read-only)
  - Placeholder always enabled for imported tools
  - Delete tool button

### Global Environment Variables
- **Expandable Section**: "Configure" button
- **Variables Available**:
  - **BYPASS_TOOL_CONSENT**: Checkbox
    - Default: false
    - Hint: "Bypass consent for tool invocation (Default: false)"
  
  - **STRANDS_TOOL_CONSOLE_MODE**: Select
    - Options: "disabled", "enabled"
    - Default: "disabled"
    - Hint: "Enable console mode for tool debugging (Default: disabled)"

### Validation
- **Required**: None (optional step)

---

## Step 5: MCP Configuration

### Purpose
Configure Model Context Protocol (MCP) clients and AgentCore Gateway connections.

### MCP Client Configuration

#### Add MCP Client
- **Button**: "➕ Add MCP Client"
- **Creates**: New client with default settings

#### Per Client Settings

##### 1. Client Name
- **Type**: Text Input
- **Placeholder**: "e.g., AWS Docs MCP"
- **Default**: "MCP Client [number]"
- **Hint**: "Give your MCP client a descriptive name"

##### 2. Enable/Disable Toggle
- **Type**: Button Toggle
- **States**: "Enabled" / "Enable"
- **Default**: Disabled

##### 3. AgentCore Gateway Toggle
- **Type**: Checkbox
- **Label**: "AgentCore Gateway"
- **Effect**: When checked, switches transport to `agentcore_gateway` and sets discovery mode to 'all'

##### 4. Transport Type
- **Type**: Select Dropdown (if not Gateway)
- **Options**:
  - **STDIO Transport**: Standard input/output
    - Fields: command, args
  - **Streamable HTTP Transport**: HTTP with streamable events
    - Fields: url
- **Note**: Gateway mode uses Streamable HTTP (fixed)

##### 5. STDIO Configuration (if transport = stdio)
- **Command**: Text Input
  - Placeholder: "e.g., uvx"
  - Hint: "The command to execute for the MCP server"
  
- **Arguments**: Text Input
  - Placeholder: "e.g., awslabs.aws-documentation-mcp-server@latest"
  - Hint: "Space-separated arguments for the command"
  
- **Placeholder Security**:
  - Replace command with placeholder (checkbox)
  - Replace arguments with placeholder (checkbox)

##### 6. HTTP/Gateway Endpoint (if transport = streamable_http or agentcore_gateway)
- **Server URL / Gateway endpoint**: Text Input
  - Placeholder: "https://your-mcp-server" or "https://your-gateway-endpoint"
  - Hint: "Provide the MCP server URL" or "Provide the AgentCore Gateway endpoint"
  
- **Placeholder Security**:
  - Replace server URL with placeholder (checkbox)

##### 7. Tool Discovery Mode (Gateway only)
- **Type**: Select Dropdown
- **Options**:
  - "Find all tools (Gateway)" - value: 'all'
  - "Semantic search (Gateway)" - value: 'semantic'
- **Default**: 'all'
- **Hint**: "AgentCore Gateway supports finding all tools or semantic discovery"
- **Semantic Query** (if semantic selected):
  - Type: Text Input
  - Placeholder: "e.g., RAG, AWS S3, Bedrock agents"
  - Hint: "Used when 'Semantic search' is selected"

##### 8. Authentication Configuration (HTTP/Gateway only)
- **Authentication Type**: Select (Gateway: fixed to "Bearer")
  - Options:
    - None
    - Basic Authentication
    - Bearer Token
    - API Key
  - Default: None (Gateway: Bearer)
  
- **Basic Auth Fields** (if basic):
  - Username: Text Input
  - Password: Password Input
  - Placeholder security checkboxes for both
  
- **Bearer Token**: Resolved in generated code (no UI input)
  
- **API Key Fields** (if api_key):
  - API Key: Password Input
  - Header Name: Text Input (default: "Authorization")
  - Placeholder security checkboxes for both

##### 9. Predefined MCP Servers
- **Quick Setup Cards**:
  - **AWS Documentation MCP**
    - Command: uvx
    - Args: awslabs.aws-documentation-mcp-server@latest
    - Transport: stdio
  
  - **AWS Diagram MCP**
    - Command: uvx
    - Args: awslabs.aws-diagram-mcp-server@latest
    - Transport: stdio

##### 10. Remove Client
- **Button**: "Remove" (red)
- **Action**: Deletes the client configuration

### Summary Section
- Shows total clients, enabled clients, and transport types used

### Validation
- **Required**: None (optional step)

---

## Step 6: Memory Configuration

### Purpose
Configure persistent memory for the agent.

### Memory Provider Selection
- **Type**: Radio Button Selection
- **Options**:
  - **AgentCore Memory**: Use AgentCore Memory for persistent storage
  - **Mem0 Memory**: Use Mem0 Memory for AI-powered memory management
- **Default**: AgentCore Memory
- **Note**: Only one provider can be selected at a time

### AgentCore Memory Configuration

#### Enable/Disable Toggle
- **Type**: Button Toggle
- **States**: "Enabled" / "Enable Memory"
- **Default**: Disabled

#### When Enabled:

##### 1. Memory ID
- **Type**: Text Input (Required)
- **Placeholder**: "e.g., memory-123abc"
- **Hint**: "Required: Unique identifier for the memory instance"
- **Placeholder Security**: Checkbox to replace with placeholder for marketplace

##### 2. Actor ID Configuration
- **Mode Selection**: Radio Buttons
  - **Runtime Dynamic**: Pass user_id at runtime (default)
  - **Manual Constant**: Use a fixed value
  - **Auto Generate**: Generate UUID automatically
  
- **Manual Constant Mode**:
  - Value: Text Input
  - Placeholder: "e.g., user-456"
  - "Generate New" button (generates UUID)
  
- **Auto Generate Mode**: Shows info message about auto-generation

##### 3. Session ID Configuration
- **Mode Selection**: Radio Buttons
  - **Runtime Dynamic**: Pass session_id at runtime (default)
  - **Manual Constant**: Use a fixed value
  - **Auto Generate**: Generate new session each run
  
- **Manual Constant Mode**:
  - Value: Text Input
  - Placeholder: "e.g., session-789"
  - "Generate New" button (generates UUID)
  
- **Auto Generate Mode**: Shows info message about auto-generation

### Mem0 Memory Configuration

#### Enable/Disable Toggle
- **Type**: Button Toggle
- **States**: "Enabled" / "Enable Mem0 Memory"
- **Default**: Disabled

#### When Enabled:

##### Environment Variables
- **MEM0_API_KEY**: Password Input
  - Placeholder: "your-mem0-api-key"
  - Hint: "Mem0 Platform API key (if set, uses Mem0 Platform)"
  - Placeholder security checkbox
  
- **OPENSEARCH_HOST**: Text Input
  - Placeholder: "https://your-opensearch-host.com"
  - Hint: "OpenSearch Host URL (if set, uses OpenSearch)"
  - Placeholder security checkbox
  
- **AWS_REGION**: Text Input
  - Placeholder: "us-west-2"
  - Default: "us-west-2"
  - Hint: "AWS Region for OpenSearch (required for OpenSearch)"
  - Placeholder security checkbox
  
- **DEV**: Checkbox
  - Default: Unchecked
  - Hint: "Enable development mode (bypasses confirmations)"

##### Backend Selection Logic
- If MEM0_API_KEY set → Uses Mem0 Platform
- If OPENSEARCH_HOST set → Uses OpenSearch
- If neither set → Uses FAISS (requires faiss-cpu package)

### Summary Section
- Shows memory provider, status, and configuration details

### Validation
- **Required**: None (optional step)

---

## Step 7: System Prompt

### Purpose
Define the agent's behavior, personality, and instructions.

### Fields & Options

#### 1. Prompt Template
- **Type**: Select Dropdown
- **Options**:
  - **Custom Prompt**: Write your own system prompt from scratch
  - **Secure General Assistant**: Security-focused AI assistant with comprehensive capabilities
  - **Secure Customer Support**: Security-aware customer service with data protection
  - **Secure Data Analyst**: Security-focused data analysis with privacy protection
  - **Secure Code Assistant**: Security-focused programming with best practices
  - **Secure DevOps Engineer**: Security-focused DevOps with infrastructure protection
- **Default**: Custom Prompt
- **Hint**: "Select a template that matches your use case, or choose 'Custom' to write from scratch"
- **Effect**: Selecting a template populates the system prompt field

#### 2. System Prompt
- **Type**: TextArea (Required)
- **Rows**: 8
- **Placeholder**: "Write a detailed system prompt that defines your agent's role, behavior, and capabilities..."
- **Validation**: Required, must be non-empty after trimming
- **Hint**: "Be specific about the agent's role, tone, capabilities, and limitations"
- **Character Count**: Displayed at bottom right

#### 3. Template Description
- **Type**: Info Card (shown when template selected)
- **Content**: Description of selected template

### Prompt Engineering Guidelines Section

#### Core Principles
- **Clarity & Specificity**: Prevent prompt confusion attacks
- **Structured Input**: Use clear section delimiters
- **Context Management**: Include necessary background information
- **Input Validation**: Implement explicit verification steps

#### Security Techniques
- **Prompt Injection Defense**: Section delimiters, markup patterns, defensive parsing
- **Adversarial Training**: Include adversarial examples, recognize attack patterns
- **Zero-Trust Context**: Treat all inputs as potentially adversarial

#### Secure Prompt Structure Templates
- **Basic Security Template**: Shows example structure
- **Validation Template**: Shows validation pattern

#### Available Tools & Capabilities
- Lists available tools by category (File Operations, System Access, Communication, AI & Media)

#### Implementation Guidelines
- **Role Definition**: How to define agent role
- **Security Boundaries**: What agent cannot do
- **Error Handling**: Edge cases and security violations
- **Output Format**: Expected response formats

### Validation
- **Required Fields**: System Prompt
- **Error Display**: Shows red error box with specific field errors

---

## Step 8: Summary

### Purpose
Review agent configuration and save.

### Summary Cards

#### 1. Basic Info
- Name
- Description
- Purpose

#### 2. Model Configuration
- Provider
- Model
- Region

#### 3. Tools & Capabilities
- Selected Tools count
- Advanced Tools count
- Memory status (Enabled/Disabled)

#### 4. System Prompt
- Preview (first 100 characters, truncated with "...")

### Actions

#### Save Agent Button
- **Location**: Header (visible after Step 1) and Footer (on final step)
- **Action**: Saves agent to workflow
- **Behavior**:
  - Single-agent workflow: Updates workflow status to 'private'
  - Multi-agent workflow: Adds/updates agent in agents array
  - Shows success banner with "Save to Library" option

#### Save to Library Button
- **Location**: Success banner (after save)
- **Action**: Publishes agent to library as 'private'
- **States**: 
  - Normal: "Save to Library"
  - Loading: "Publishing..." with spinner

#### Show Agent Code Button
- **Location**: Header
- **Action**: Opens fullscreen debug overlay with generated code
- **Features**: 
  - Agent file preview
  - Tools file preview
  - Requirements file preview
  - Environment file preview
  - IAM policy preview
  - Main file preview
  - Download project structure (ZIP)

### Validation
- **Required**: All previous step validations must pass
- **No additional validation** on summary step

---

## Navigation & Controls

### Header
- **Step Title**: Current step name
- **Step Counter**: "Step X of 8"
- **Progress Bar**: Visual progress indicator (percentage based on step)
- **Show Agent Code Button**: Opens debug overlay
- **Save Agent Button**: Visible after Step 1
- **Step Indicators**: Numbered circles (1-8), clickable to jump to step

### Footer
- **Previous Button**: 
  - Disabled on Step 1
  - Navigates to previous step
  - Clears validation errors
  
- **Next Button**: 
  - Validates current step
  - Shows errors if validation fails
  - Navigates to next step on success
  - Replaced by "Save Agent" button on final step

### Step Navigation
- **Direct Step Access**: Click numbered circles in header
- **Validation**: Prevents jumping forward if current step has errors
- **Backward Navigation**: Always allowed (no validation)

### Error Handling
- **Validation Errors**: Red error boxes at top of step
- **Field-Level Errors**: Red borders on invalid inputs
- **Alert Messages**: Popup alerts for validation failures
- **Error Clearing**: Errors cleared on successful navigation

### Success States
- **Save Success Banner**: Green banner at bottom after save
  - Message: "Agent configuration saved successfully."
  - Actions: "Save to Library" and "Close" buttons

---

## Data Persistence

### Auto-Save
- **Removed**: No automatic draft saving
- **Manual Save**: User must click "Save Agent" button

### Builder State
- **Storage**: Saved to backend via `agentApi.getBuilderState()`
- **Loading**: Automatically loads when editing existing agent
- **Last Saved Step**: Tracks progress through steps

### Workflow Integration
- **Single-Agent Workflow**: Agent saved directly to workflow
- **Multi-Agent Workflow**: Agent added/updated in agents array
- **Status**: Workflows saved as 'private' by default

---

## Special Features

### Debug Tab / Show Agent Code
- **Access**: "Show Agent Code" button in header
- **Features**:
  - Fullscreen overlay
  - Generated code preview for all files
  - Download project structure as ZIP
  - File tree navigation
  - Syntax highlighting

### Placeholder Security
- **Purpose**: Protect sensitive data when publishing to marketplace
- **Available For**:
  - MCP client credentials (command, args, URLs, auth tokens)
  - Memory IDs and configuration
  - Tool environment variables
  - Custom tool environment variables
- **Implementation**: Checkbox per sensitive field

### Reasoning Constraints
- **Auto-Validation**: When reasoning enabled, validates model parameters
- **Auto-Adjustment**: "Apply Changes" button to fix constraint violations
- **Constraints**:
  - top_p ≥ 0.95
  - temperature = 1.0
  - max_tokens > budgetTokens

### Model Selection Impact
- **Auto-Configuration**: Selecting model auto-fills:
  - Model ID
  - Temperature (model default)
  - Max Tokens (model max)
- **Preserves**: User's topP, region, stopSequences settings

---

## Validation Summary

### Step 1 (Agent Identity)
- ✅ Name: Required
- ✅ Description: Required

### Step 2 (Model Provider)
- ✅ Model Provider: Required
- ✅ Model ID: Required

### Step 3 (Model Capabilities)
- ✅ At least one capability must be enabled

### Step 4 (Tools)
- ⚠️ Optional (no validation)

### Step 5 (MCP Configuration)
- ⚠️ Optional (no validation)

### Step 6 (Memory Configuration)
- ⚠️ Optional (no validation)

### Step 7 (System Prompt)
- ✅ System Prompt: Required

### Step 8 (Summary)
- ⚠️ No validation (review only)

---

## Default Values

### Agent Identity
- Name: "" (empty)
- Avatar: None
- Description: "" (empty)
- Use Case: None

### Model Provider
- Provider: "bedrock"
- Model: "us.anthropic.claude-3-7-sonnet-20250219-v1:0"
- Temperature: 0.7
- Max Tokens: 4096
- Top P: 0.8
- Streaming: true
- Region: "us-west-2"
- Stop Sequences: "" (empty)

### Model Capabilities
- Guardrails: Disabled
- Prompt Caching: Disabled
- Tool Caching: Disabled
- Reasoning: Disabled

### Tools
- Selected Tools: [] (empty array)
- Custom Tools: [] (empty array)
- Marketplace Tools: [] (empty array)
- Global Env Vars: {} (empty object)

### MCP
- Enabled: false
- Clients: [] (empty array)

### Memory
- Provider: "agentcore"
- Enabled: false
- Actor ID Mode: "runtime_dynamic"
- Session ID Mode: "runtime_dynamic"

### System Prompt
- Template: "custom"
- Prompt: "You are a helpful AI assistant."

---

## Complete Field Reference

### All Input Types
1. **Text Input**: Single-line text
2. **TextArea**: Multi-line text
3. **Select Dropdown**: Single selection from options
4. **Radio Buttons**: Single selection from options
5. **Checkbox**: Boolean toggle
6. **Range Slider**: Numeric value with min/max
7. **Number Input**: Numeric value with min/max
8. **Password Input**: Masked text input
9. **Monaco Editor**: Code editor (Python syntax)

### All Range Values
- **Temperature**: 0.0 - 1.0 (step: 0.1)
- **Top P**: 0.0 - 1.0 (step: 0.1)
- **Max Tokens**: 1 - [model max] (varies by model)
- **Guardrail Version**: 1 - 10
- **Reasoning Budget**: 1024 - 8192

### All Select Options
- **Use Cases**: 13 options
- **Avatars**: 10 options
- **Models**: 7 options
- **AWS Regions**: 4 options
- **Guardrail Trace**: 3 options
- **Processing Mode**: 2 options
- **Memory Provider**: 2 options
- **Actor ID Mode**: 3 options
- **Session ID Mode**: 3 options
- **Transport Type**: 2-3 options (varies by context)
- **Discovery Mode**: 2 options (Gateway only)
- **Auth Type**: 4 options
- **Prompt Templates**: 6 options
- **Console Mode**: 2 options

---

This specification covers every field, option, range, and choice available in the Agent Builder UI at the time of documentation.

