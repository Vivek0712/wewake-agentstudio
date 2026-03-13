# Multi-Agent Workflow Rework - Complete Plan

## Overview
This document outlines the comprehensive rework of the multi-agent workflow system, including agent creation, role assignment, UI improvements, and code generation.

## 1. Agent Creation Process

### Current Issues:
- Role assignment happens automatically (first = orchestrator)
- No explicit user choice for agent roles
- Confusing flow for adding agents to multi-agent workflows

### New Design:
1. **Role Selection Step**: Add explicit role selection when creating agents in multi-agent workflows
2. **Clear Agent Types**: Show orchestrator vs tool agent requirements upfront
3. **Validation**: Ensure required roles are assigned (e.g., one orchestrator for Agent as Tools)

## 2. Role Assignment

### Current Issues:
- Roles assigned automatically based on index
- Can only change roles after creation
- Not clear which agent is orchestrator vs tool

### New Design:
1. **Explicit Role Selection**: User selects role when creating agent
2. **Role Management UI**: Better UI for viewing and changing roles
3. **Role Validation**: Ensure only one orchestrator in Agent as Tools pattern

## 3. UI Improvements

### Agent Creation Flow:
- Add role selection step for multi-agent workflows
- Show pattern-specific requirements
- Better visual indicators for agent roles

### WorkflowDetailsModal:
- Clear role indicators
- Easy role switching
- Pattern-specific agent display

## 4. Code Generation

### Ensure:
- All agents use actual agent names in filenames
- Proper orchestrator detection by role
- Correct wrapper tools generation
- Proper imports and structure

## Implementation Steps

1. Add role selection to AgentBuilder
2. Update agent creation flow
3. Improve WorkflowDetailsModal UI
4. Fix code generation to use actual names
5. Add role validation

