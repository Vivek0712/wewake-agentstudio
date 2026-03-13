# AWS Authentication Fix for Multi-Agent Workflows

## 🚨 **Issue Identified**

The error `UnrecognizedClientException: The security token included in the request is invalid` occurs because the generated multi-agent workflow is trying to use AWS Bedrock without proper AWS credentials configured.

## 🔧 **Root Cause**

The generated `.env` files contain placeholder values:
```
AWS_ACCESS_KEY_ID=your_access_key_here
AWS_SECRET_ACCESS_KEY=your_secret_key_here
```

These need to be replaced with actual AWS credentials.

## ✅ **Solution Steps**

### **Option A: Quick Fix (Recommended)**

**The generated `.env` files now have AWS credentials commented out by default.** This means the code will use your system's default AWS credentials (from AWS CLI profile, IAM roles, or environment variables).

1. **If you have AWS CLI configured**:
   ```bash
   # Verify your AWS CLI configuration
   aws sts get-caller-identity
   ```

2. **If you don't have AWS CLI configured**:
   ```bash
   # Configure AWS CLI
   aws configure
   ```

3. **Run the workflow**:
   ```bash
   python main.py
   ```

### **Option B: Use Environment Variables**

If you prefer to use environment variables:

```bash
# Set environment variables
export AWS_ACCESS_KEY_ID=your_access_key
export AWS_SECRET_ACCESS_KEY=your_secret_key
export AWS_DEFAULT_REGION=us-west-2

# Run the workflow
python main.py
```

### **Option C: Uncomment in .env File**

If you want to use credentials in the `.env` file:

1. **Edit the `.env` file**:
   ```bash
   nano .env
   ```

2. **Uncomment and set the credentials**:
   ```bash
   # AWS Configuration (COMMENTED OUT - Uses system default credentials)
   # Uncomment and set these if you want to use specific credentials in this file
   AWS_ACCESS_KEY_ID=your_actual_access_key
   AWS_SECRET_ACCESS_KEY=your_actual_secret_key
   AWS_DEFAULT_REGION=us-west-2
   ```

### **Step 1: Get AWS Credentials (Only if needed)**

#### **Option A: AWS Access Keys (Recommended for Development)**

1. **Go to AWS Console**:
   - Navigate to [AWS IAM Console](https://console.aws.amazon.com/iam/)
   - Sign in with your AWS account

2. **Create IAM User** (if you don't have one):
   ```bash
   # Create IAM user
   aws iam create-user --user-name bedrock-agent-user
   ```

3. **Attach Bedrock Policy**:
   ```bash
   # Create policy document
   cat > bedrock-policy.json << EOF
   {
     "Version": "2012-10-17",
     "Statement": [
       {
         "Effect": "Allow",
         "Action": [
           "bedrock:InvokeModelWithResponseStream",
           "bedrock:InvokeModel",
           "bedrock:GetFoundationModel",
           "bedrock:ListFoundationModels"
         ],
         "Resource": "*"
       }
     ]
   }
   EOF
   
   # Attach policy to user
   aws iam put-user-policy --user-name bedrock-agent-user --policy-name BedrockPolicy --policy-document file://bedrock-policy.json
   ```

4. **Generate Access Keys**:
   ```bash
   aws iam create-access-key --user-name bedrock-agent-user
   ```

5. **Save the credentials**:
   - Copy the `AccessKeyId` and `SecretAccessKey`
   - Keep them secure and never commit them to version control

#### **Option B: AWS CLI Profile (Alternative)**

1. **Configure AWS CLI**:
   ```bash
   aws configure
   ```

2. **Enter your credentials**:
   ```
   AWS Access Key ID: [Your Access Key]
   AWS Secret Access Key: [Your Secret Key]
   Default region name: us-west-2
   Default output format: json
   ```

### **Step 2: Update Environment Files**

#### **For Multi-Agent Workflows**

1. **Navigate to your downloaded workflow directory**:
   ```bash
   cd /path/to/your/downloaded/workflow
   ```

2. **Update the main `.env` file**:
   ```bash
   # Edit the main .env file
   nano .env
   ```

3. **Replace the placeholder values**:
   ```bash
   # AWS Configuration
   AWS_ACCESS_KEY_ID=AKIAIOSFODNN7EXAMPLE
   AWS_SECRET_ACCESS_KEY=wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY
   AWS_DEFAULT_REGION=us-west-2
   
   # Bedrock Configuration
   BEDROCK_MODEL_ID=us.anthropic.claude-3-7-sonnet-20250219-v1:0
   BEDROCK_REGION=us-west-2
   
   # Agent Configuration
   AGENT_NAME=Your Agent Name
   AGENT_DESCRIPTION=Your Agent Description
   
   # Tool Configuration
   BYPASS_TOOL_CONSENT=true
   ```

4. **Update agent-specific `.env` files** (if they exist):
   ```bash
   # Update orchestrator .env
   nano orchestrator/.env
   
   # Update tool agent .env files
   nano tool_agent_1/.env
   nano tool_agent_2/.env
   # ... repeat for each tool agent
   ```

### **Step 3: Verify AWS Access**

1. **Test AWS credentials**:
   ```bash
   aws sts get-caller-identity
   ```

2. **Test Bedrock access**:
   ```bash
   aws bedrock list-foundation-models --region us-west-2
   ```

3. **Test specific model access**:
   ```bash
   aws bedrock invoke-model \
     --model-id us.anthropic.claude-3-7-sonnet-20250219-v1:0 \
     --body '{"prompt": "Hello"}' \
     --region us-west-2
   ```

### **Step 4: Run the Multi-Agent Workflow**

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the workflow**:
   ```bash
   python main.py
   ```

3. **Test the interactive interface**:
   ```
   🔄 Starting My Workflow (Agent as Tools pattern)...
   🤖 Orchestrator agent loaded with access to tool agents
   💡 Type 'exit', 'quit', or 'bye' to end the session
   ============================================================
   👤 You: Hello, how can you help me?
   ```

## 🔒 **Security Best Practices**

### **1. Never Commit Credentials**
```bash
# Add .env to .gitignore
echo ".env" >> .gitignore
echo "*.env" >> .gitignore
```

### **2. Use Environment Variables**
```bash
# Set environment variables
export AWS_ACCESS_KEY_ID=your_access_key
export AWS_SECRET_ACCESS_KEY=your_secret_key
export AWS_DEFAULT_REGION=us-west-2
```

### **3. Use AWS IAM Roles (Production)**
```bash
# For production, use IAM roles instead of access keys
aws configure set role_arn arn:aws:iam::123456789012:role/YourRoleName
```

### **4. Rotate Credentials Regularly**
```bash
# Create new access keys
aws iam create-access-key --user-name bedrock-agent-user

# Delete old access keys
aws iam delete-access-key --user-name bedrock-agent-user --access-key-id OLD_KEY_ID
```

## 🚨 **Troubleshooting**

### **Common Issues**

1. **Invalid Credentials**:
   ```bash
   # Verify credentials
   aws sts get-caller-identity
   ```

2. **Insufficient Permissions**:
   ```bash
   # Check if user has Bedrock permissions
   aws iam get-user-policy --user-name bedrock-agent-user --policy-name BedrockPolicy
   ```

3. **Wrong Region**:
   ```bash
   # Verify region
   aws configure get region
   ```

4. **Model Not Available**:
   ```bash
   # List available models
   aws bedrock list-foundation-models --region us-west-2
   ```

### **Debug Commands**

```bash
# Test AWS CLI
aws --version

# Test credentials
aws sts get-caller-identity

# Test Bedrock access
aws bedrock list-foundation-models --region us-west-2

# Test specific model
aws bedrock invoke-model \
  --model-id us.anthropic.claude-3-7-sonnet-20250219-v1:0 \
  --body '{"prompt": "Hello"}' \
  --region us-west-2
```

## 📋 **Checklist**

- [ ] AWS account created and active
- [ ] IAM user created with Bedrock permissions
- [ ] Access keys generated and saved securely
- [ ] `.env` files updated with real credentials
- [ ] AWS CLI configured (optional)
- [ ] Credentials tested with `aws sts get-caller-identity`
- [ ] Bedrock access tested with `aws bedrock list-foundation-models`
- [ ] Multi-agent workflow runs without authentication errors

## 🎯 **Expected Result**

After following these steps, your multi-agent workflow should run successfully:

```
🔄 Starting My Workflow (Agent as Tools pattern)...
🤖 Orchestrator agent loaded with access to tool agents
💡 Type 'exit', 'quit', or 'bye' to end the session
============================================================
👤 You: Hello, how can you help me?
🤖 Orchestrator is thinking...
🔄 Streaming response:
Hello! I'm your orchestrator agent and I'm here to help you...
```

## 📞 **Support**

If you continue to experience issues:

1. **Check AWS Console** for any service limits or restrictions
2. **Verify your AWS account** has access to Bedrock models
3. **Contact AWS Support** if you need help with IAM or Bedrock access
4. **Check the generated logs** for more detailed error information

---

**Note**: This guide assumes you have an AWS account with access to Amazon Bedrock. If you don't have access to Bedrock, you'll need to request access through the AWS Console.
