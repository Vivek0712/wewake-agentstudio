# WeWake AgentStudio Specifications

This directory contains comprehensive specifications for all features of the WeWake AgentStudio platform.

## Organization

Specs are organized by feature area:

### Core Platform Features
- `agent-builder/` - Visual agent creation and configuration
- `workflow-builder/` - Multi-agent workflow orchestration
- `marketplace/` - Public agent/tool/workflow sharing
- `library/` - Private agent/tool/workflow storage
- `code-generation/` - Strands SDK code generation engine

### Infrastructure & Services
- `authentication/` - User authentication and session management
- `storage/` - DynamoDB and S3 storage services
- `deployment/` - AWS deployment and runtime
- `observability/` - Monitoring and logging

### Advanced Features
- `multi-agent-patterns/` - Agent collaboration patterns
- `tool-system/` - Custom tools and MCP integration
- `memory-system/` - Agent memory and context
- `guardrails/` - Safety and compliance

### User Experience
- `dashboard/` - Homepage and metrics
- `navigation/` - UI navigation and routing
- `modals/` - User interaction modals
- `responsive-design/` - Mobile and desktop UX

## Spec Format

Each spec follows the Kiro spec format:
- `requirements.md` - User stories and acceptance criteria (EARS format)
- `design.md` - Architecture, components, and correctness properties
- `tasks.md` - Implementation task list

## Getting Started

To work on a feature:
1. Navigate to the feature's spec directory
2. Review the requirements and design documents
3. Execute tasks from the tasks.md file
4. Use hooks and steering files for guidance

## Related Resources

- `/hooks/` - Automated agent hooks for development workflows
- `/steering/` - Context and guidelines for AI assistance
