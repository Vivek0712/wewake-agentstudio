# EC2 Deployment Guide for WeWake Agent Studio

This guide will help you deploy your WeWake Agent Studio application on an AWS EC2 instance.

## Prerequisites

- AWS Account with EC2 access
- GitHub repository with your code
- Basic knowledge of AWS EC2 and SSH

## Step 1: Launch EC2 Instance

### 1.1 Instance Configuration
- **Instance Type**: t3.medium or t3.large (recommended for development)
- **AMI**: Amazon Linux 2023 (latest)
- **Storage**: 20GB gp3 (minimum)
- **Security Group**: Create new with the following rules:
  - SSH (Port 22) - Your IP
  - HTTP (Port 80) - 0.0.0.0/0
  - HTTPS (Port 443) - 0.0.0.0/0
  - Custom TCP (Port 5001) - 0.0.0.0/0 (for Flask backend)
  - Custom TCP (Port 3000) - 0.0.0.0/0 (for React dev server)

### 1.2 Key Pair
- Create or select an existing key pair
- Download the .pem file and keep it secure

## Step 2: Connect to EC2 Instance

```bash
# Replace with your instance details
ssh -i /path/to/your-key.pem ec2-user@your-instance-public-ip
```

## Step 3: Update System and Install Dependencies

```bash
# Update system
sudo yum update -y

# Install Python 3.9+ and pip
sudo yum install python3 python3-pip -y

# Install Node.js 18+ and npm
curl -fsSL https://rpm.nodesource.com/setup_18.x | sudo bash -
sudo yum install nodejs -y

# Install Git
sudo yum install git -y

# Install nginx (for production deployment)
sudo yum install nginx -y

# Install PM2 for process management
sudo npm install -g pm2

# Install build tools
sudo yum groupinstall "Development Tools" -y
```

## Step 4: Clone Your Repository

```bash
# Navigate to home directory
cd ~

# Clone your repository
git clone https://github.com/yourusername/wewake-agentstudio.git

# Navigate to project directory
cd wewake-agentstudio
```

## Step 5: Set Up Backend (Flask)

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create environment file
cat > .env << EOF
# AWS Configuration
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=your_access_key
AWS_SECRET_ACCESS_KEY=your_secret_key

# Cognito Configuration (if using)
COGNITO_USER_POOL_ID=your_user_pool_id
COGNITO_CLIENT_ID=your_client_id
COGNITO_CLIENT_SECRET=your_client_secret

# Flask Configuration
FLASK_ENV=production
FLASK_DEBUG=False
SECRET_KEY=your_secret_key_here

# CORS Configuration
CORS_ORIGINS=http://your-domain.com,https://your-domain.com
EOF

# Deactivate virtual environment
deactivate
```

## Step 6: Set Up Frontend (React)

```bash
# Navigate to frontend directory
cd ../frontend

# Install dependencies
npm install

# Build for production
npm run build
```

## Step 7: Configure Nginx

```bash
# Create nginx configuration
sudo tee /etc/nginx/conf.d/wewake-agentstudio.conf > /dev/null << EOF
server {
    listen 80;
    server_name your-instance-public-ip;

    # Serve React frontend
    location / {
        root /home/ec2-user/wewake-agentstudio/frontend/build;
        try_files \$uri \$uri/ /index.html;
        add_header Cache-Control "no-cache, no-store, must-revalidate";
    }

    # Proxy API requests to Flask backend
    location /api/ {
        proxy_pass http://localhost:5001;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
    }

    # Health check endpoint
    location /health {
        proxy_pass http://localhost:5001/;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
    }
}
EOF

# Test nginx configuration
sudo nginx -t

# Start nginx
sudo systemctl start nginx
sudo systemctl enable nginx
```

## Step 8: Set Up PM2 for Process Management

```bash
# Navigate to backend directory
cd ~/wewake-agentstudio/backend

# Create PM2 ecosystem file
cat > ecosystem.config.js << EOF
module.exports = {
  apps: [{
    name: 'wewake-backend',
    script: 'app.py',
    interpreter: '/home/ec2-user/wewake-agentstudio/backend/venv/bin/python',
    cwd: '/home/ec2-user/wewake-agentstudio/backend',
    env: {
      NODE_ENV: 'production',
      PORT: 5001
    },
    instances: 1,
    autorestart: True,
    watch: False,
    max_memory_restart: '1G',
    error_file: '/home/ec2-user/wewake-agentstudio/backend/logs/err.log',
    out_file: '/home/ec2-user/wewake-agentstudio/backend/logs/out.log',
    log_file: '/home/ec2-user/wewake-agentstudio/backend/logs/combined.log',
    time: True
  }]
};
EOF

# Create logs directory
mkdir -p logs

# Start the application with PM2
pm2 start ecosystem.config.js

# Save PM2 configuration
pm2 save

# Set up PM2 to start on boot
pm2 startup
```

## Step 9: Configure Firewall (Security Groups)

Make sure your EC2 security group allows:
- Port 22 (SSH) - Your IP only
- Port 80 (HTTP) - 0.0.0.0/0
- Port 443 (HTTPS) - 0.0.0.0/0 (for SSL later)

## Step 10: Test Your Deployment

1. **Access your application**: `http://your-instance-public-ip`
2. **Test API health**: `http://your-instance-public-ip/health`
3. **Check logs**: `pm2 logs wewake-backend`

## Step 11: SSL Certificate (Optional but Recommended)

```bash
# Install Certbot
sudo yum install certbot python3-certbot-nginx -y

# Get SSL certificate (replace with your domain)
sudo certbot --nginx -d your-domain.com

# Auto-renewal
sudo crontab -e
# Add this line: 0 12 * * * /usr/bin/certbot renew --quiet
```

## Step 12: Domain Configuration

1. **Point your domain** to your EC2 instance's public IP
2. **Update nginx configuration** with your domain name
3. **Update CORS settings** in your Flask app
4. **Update environment variables** with your domain

## Useful Commands

```bash
# Check application status
pm2 status

# View logs
pm2 logs wewake-backend

# Restart application
pm2 restart wewake-backend

# Stop application
pm2 stop wewake-backend

# Check nginx status
sudo systemctl status nginx

# View nginx logs
sudo tail -f /var/log/nginx/error.log
sudo tail -f /var/log/nginx/access.log

# Update application
cd ~/wewake-agentstudio
git pull
cd frontend && npm run build
cd ../backend && pm2 restart wewake-backend
```

## Troubleshooting

### Common Issues:

1. **Port 5001 not accessible**: Check security group rules
2. **Nginx not serving files**: Check file permissions and paths
3. **PM2 not starting**: Check Python path and virtual environment
4. **CORS errors**: Update CORS_ORIGINS in .env file

### Debug Commands:

```bash
# Check if ports are listening
sudo netstat -tlnp

# Check nginx configuration
sudo nginx -t

# Check PM2 processes
pm2 list

# Check system resources
htop
df -h
```

## Security Considerations

1. **Update security groups** to restrict access
2. **Use SSH keys** instead of passwords
3. **Keep system updated** regularly
4. **Monitor logs** for suspicious activity
5. **Use HTTPS** in production
6. **Secure environment variables**

## Next Steps

1. Set up monitoring and logging
2. Configure automated backups
3. Set up CI/CD pipeline
4. Configure load balancing (if needed)
5. Set up database (if using external DB)

Your application should now be accessible at `http://your-instance-public-ip`!
