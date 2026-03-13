# Database Inventory Report

**Generated**: 2025-11-14  
**Region**: us-east-1  
**Total Tables**: 13

---

## 📊 WeWake Agent Studio Tables

### ✅ Active Tables (With Data)

#### 1. **dev-agentic-workflows** - 1 item
**Purpose**: Stores all workflows (single-agent and multi-agent)

**Workflow Details:**
- **Workflow ID**: `fb08b8cb-9085-4fff-a57d-e429e1984eec`
- **Name**: `test1`
- **Type**: `single_agent`
- **Status**: `draft`
- **User ID**: `a3ba7d14-4e42-4196-a35a-7c81a69c9a49`
- **Created**: 2025-11-14T18:12:47.430274+00:00
- **Agents Count**: 1

**Agent in Workflow:**
- **Agent ID**: `agent_1763144002266_4kl2dseqa`
- **Name**: `test1`
- **Model**: `us.anthropic.claude-3-7-sonnet-20250219-v1:0` (Claude 4 Sonnet)
- **Selected Tools**: 2 tools
- **Custom Tools**: 0
- **MCP Enabled**: False
- **Memory Enabled**: False

#### 2. **user-leads** - 1 item
**Purpose**: Stores user name/email information (MVP mode)

**User Details:**
- **User ID**: `a3ba7d14-4e42-4196-a35a-7c81a69c9a49`
- **Name**: `Vivek Raja P S`
- **Email**: `vivekraja98@gmail.com`
- **Status**: `lead`

#### 3. **user-dashboard-stats** - 4 items
**Purpose**: Stores user statistics and metrics

**Details:**
- All 4 items belong to user: `a3ba7d14-4e42-4196-a35a-7c81a69c9a49`
- Contains dashboard statistics and metrics

---

### ⚪ Empty Tables (No Data)

#### 4. **agents** - 0 items
**Purpose**: Stores reusable agent configurations (Library)
**Status**: Empty - No agents published to Library yet

#### 5. **tools** - 0 items
**Purpose**: Stores reusable tool configurations (Library)
**Status**: Empty - No tools published to Library yet

#### 6. **user_library** - 0 items
**Purpose**: Stores published library items
**Status**: Empty - No items in Library yet

#### 7. **marketplace_tools** - 0 items
**Purpose**: Stores public marketplace tools
**Status**: Empty - No tools in Marketplace yet

---

## 🔍 Other Tables (Non-WeWake Agent Studio)

### Testing/Monitoring Tables

#### 8. **agent-metrics** - 495 items
**Purpose**: Appears to be metrics/analytics data
**Note**: Likely from testing or monitoring system

#### 9. **agent_executions_dev** - 98 items
**Purpose**: Appears to be agent execution logs
**Status**: All items show `status: SUCCESS`
**Note**: Likely from development/testing

### AML (Anti-Money Laundering) Tables

These tables appear to be from a different project/system:

#### 10. **aml_actimize_rules** - 14 items
**Purpose**: AML Actimize rules configuration

#### 11. **aml_customer_kyc** - 100 items
**Purpose**: Customer KYC (Know Your Customer) data
**Note**: Contains customer names and KYC information

#### 12. **aml_scenarios** - 30 items
**Purpose**: AML scenario configurations

#### 13. **aml_transaction_history** - 100 items
**Purpose**: Transaction history for AML analysis

---

## 📈 Summary Statistics

### WeWake Agent Studio Data
- **Total Workflows**: 1
- **Total Agents (in Library)**: 0
- **Total Tools (in Library)**: 0
- **Total Users**: 1
- **Total Library Items**: 0
- **Total Marketplace Items**: 0

### Workflow Breakdown
- **Single-Agent Workflows**: 1
- **Multi-Agent Workflows**: 0
- **Draft Workflows**: 1
- **Published Workflows**: 0
- **Private Workflows**: 0

### Agent Configuration Summary
- **Agents with Tools**: 1 (2 tools selected)
- **Agents with Custom Tools**: 0
- **Agents with MCP**: 0
- **Agents with Memory**: 0
- **Model Used**: Claude 4 Sonnet (1 agent)

---

## 🔑 Key Identifiers

### User
- **User ID**: `a3ba7d14-4e42-4196-a35a-7c81a69c9a49`
- **Name**: Vivek Raja P S
- **Email**: vivekraja98@gmail.com

### Workflow
- **Workflow ID**: `fb08b8cb-9085-4fff-a57d-e429e1984eec`
- **Name**: test1
- **Status**: draft

### Agent
- **Agent ID**: `agent_1763144002266_4kl2dseqa`
- **Name**: test1
- **Model**: Claude 4 Sonnet

---

## 📝 Notes

1. **Current State**: The system has 1 draft workflow with 1 agent
2. **Library**: No agents or tools have been published to the Library yet
3. **Marketplace**: No items have been published to the Marketplace yet
4. **Other Tables**: The AML tables and some metrics tables appear to be from different projects/systems sharing the same AWS account
5. **User Activity**: Single user with 1 workflow created

---

## 🎯 Recommendations

1. **Workflow Status**: The workflow `test1` is in `draft` status - consider completing and saving it
2. **Library Publishing**: Consider publishing agents/tools to Library for reuse
3. **Marketplace**: No marketplace items yet - consider publishing when ready
4. **Data Cleanup**: Consider cleaning up or isolating the AML tables if they're not needed for this project

---

## 📊 Table Usage Summary

| Table Name | Items | Purpose | Status |
|------------|-------|---------|--------|
| dev-agentic-workflows | 1 | Workflow storage | ✅ Active |
| agents | 0 | Agent Library | ⚪ Empty |
| tools | 0 | Tool Library | ⚪ Empty |
| user-leads | 1 | User information | ✅ Active |
| user-dashboard-stats | 4 | User statistics | ✅ Active |
| user_library | 0 | Library items | ⚪ Empty |
| marketplace_tools | 0 | Marketplace tools | ⚪ Empty |
| agent-metrics | 495 | Metrics (other project?) | ⚠️ Other |
| agent_executions_dev | 98 | Execution logs (other project?) | ⚠️ Other |
| aml_* tables | 244 | AML system (other project) | ⚠️ Other |

---

**Report Generated**: 2025-11-14T23:57:22  
**Region**: us-east-1  
**Database**: AWS DynamoDB

