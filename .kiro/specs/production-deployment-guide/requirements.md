# WeWake Agent Studio - Production EC2 Deployment Guide

Complete guide for deploying WeWake Agent Studio on AWS EC2 with custom domain and SSL.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [EC2 Instance Setup](#ec2-instance-setup)
3. [Initial Deployment](#initial-deployment)
4. [Custom Domain Configuration](#custom-domain-configuration)
5. [SSL Certificate Setup](#ssl-certificate-setup)
6. [Post-Deployment](#post-deployment)
7. [Maintenance](#maintenance)
8. [Troubleshooting](#troubleshooting)

---

## Prerequisites

### Required

- AWS Account with EC2 access
- Custom domain (e.g., from Route 53, GoDaddy, Namecheap, etc.)
- AWS IAM credentials (Access Key ID and Secret Access Key)
- SSH client installed on your local machine
- Git repository with your code (or use direct clone from GitHub)

### Recommended Knowledge

- Basic understanding of AWS EC2
- Familiarity with SSH and terminal commands
- Understanding of DNS configuration
- Basic knowledge of Nginx and web servers

---

## EC2 Instance Setup

### Step 1: Launch EC2 Instance

1. **Log in to AWS Console** → Navigate to EC2

2. **Launch Instance** with the following specifications:

   **Basic Configuration:**
   - **Name**: `wewake-agent-studio-production`
   - **AMI**: Amazon Linux 2023 (latest)
   - **Instance Type**: 
     - Development/Testing: `t3.medium` (2 vCPU, 4 GB RAM)
     - Production: `t3.large` or higher (2 vCPU, 8 GB RAM)

   **Network Settings:**
   - **VPC**: Default (or your custom VPC)
   - **Auto-assign public IP**: Enabled
   - **Firewall (Security Group)**: Create new or use existing

3. **Configure Security Group:**

   Create a security group with these inbound rules:

   | Type  | Protocol | Port Range | Source    | Description           |
   |-------|----------|------------|-----------|-----------------------|
   | SSH   | TCP      | 22         | Your IP   | SSH access            |
   | HTTP  | TCP      | 80         | 0.0.0.0/0 | HTTP web traffic      |
   | HTTPS | TCP      | 443        | 0.0.0.0/0 | HTTPS web traffic     |

   **⚠️ Important**: Set SSH source to "My IP" for security, not 0.0.0.0/0

4. **Storage Configuration:**
   - **Size**: Minimum 20 GB (recommended 30 GB for production)
   - **Type**: gp3 (General Purpose SSD)

5. **Key Pair:**
   - Create a new key pair or use existing
   - Download the `.pem` file and keep it secure
   - Set permissions: `chmod 400 your-key.pem`

6. **Launch Instance**

### Step 2: Allocate Elastic IP (Recommended)

For production, use an Elastic IP to ensure your IP doesn't change on restart:

1. Go to **EC2 → Elastic IPs**
2. Click **Allocate Elastic IP address**
3. After allocation, click **Actions → Associate Elastic IP address**
4. Select your instance and associate

**Note**: Record your instance's public IP address - you'll need it for DNS configuration.

---

## Initial Deployment

### Step 1: Connect to Your EC2 Instance

```bash
# Replace with your key file and instance IP
ssh -i /path/to/your-key.pem ec2-user@your-instance-ip
```

### Step 2: Upload Deployment Script

**Option A: Clone from GitHub (Recommended)**

```bash
# Install git if not already installed
sudo yum install git -y

# Clone your repository
git clone https://github.com/yourusername/wewake-agentstudio.git
cd wewake-agentstudio
```

**Option B: Upload from local machine**

On your local machine:
```bash
# Upload the deployment script
scp -i /path/to/your-key.pem deploy_ec2_production.sh ec2-user@your-instance-ip:~/

# SSH into the instance
ssh -i /path/to/your-key.pem ec2-user@your-instance-ip

# Clone the repository
git clone https://github.com/yourusername/wewake-agentstudio.git
cd wewake-agentstudio
```

### Step 3: Run Deployment Script

```bash
# Make the script executable
chmod +x deploy_ec2_production.sh

# Run the deployment script
./deploy_ec2_production.sh
```

The script will:
1. ✅ Update system packages
2. ✅ Install Python 3.11, Node.js 18, Nginx, PM2
3. ✅ Set up backend with virtual environment
4. ✅ Install Python dependencies
5. ✅ Build React frontend
6. ✅ Configure Nginx
7. ✅ Set up PM2 process manager
8. ✅ Start the application

### Step 4: Configure Environment Variables

The script creates a template `.env` file. Update it with your actual credentials:

```bash
cd ~/wewake-agentstudio/backend
nano .env
```

Update these values:
```bash
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=your_actual_access_key
AWS_SECRET_ACCESS_KEY=your_actual_secret_key
```

**⚠️ Security Note**: Never commit `.env` files to version control!

### Step 5: Create DynamoDB Tables

```bash
cd ~/wewake-agentstudio/backend
source venv/bin/activate
python deploy_tables.py create
```

This creates the required DynamoDB tables:
- `wewake-agents-{env}`
- `wewake-workflows-{env}`
- `wewake-user-leads-{env}`

### Step 6: Restart Application

```bash
pm2 restart wewake-backend
pm2 save
```

### Step 7: Verify Deployment

Test your application:

```bash
# Get your instance IP
INSTANCE_IP=$(curl -s http://169.254.169.254/latest/meta-data/public-ipv4)

# Test health endpoint
curl http://$INSTANCE_IP/health

# Expected response:
# {"status":"healthy","service":"WeWake Agent Studio Backend API - MVP",...}
```

Visit in browser: `http://your-instance-ip`

---

## Custom Domain Configuration

### Step 1: Configure DNS

#### Using AWS Route 53

1. Go to **Route 53 → Hosted Zones**
2. Select your domain (or create a hosted zone)
3. Click **Create Record**
4. Configure:
   - **Record name**: `app` (for app.yourdomain.com) or leave empty (for yourdomain.com)
   - **Record type**: `A`
   - **Value**: Your EC2 instance's Elastic IP
   - **TTL**: `300`
5. Click **Create records**

#### Using Other DNS Providers (GoDaddy, Namecheap, etc.)

1. Log in to your domain registrar
2. Navigate to DNS settings
3. Create A record:
   - **Host/Name**: `@` (root domain) or `app` (subdomain)
   - **Type**: `A`
   - **Points to/Value**: Your EC2 Elastic IP
   - **TTL**: `300` seconds

### Step 2: Wait for DNS Propagation

DNS propagation can take 5 minutes to 48 hours. Check status:

```bash
# On your local machine
dig yourdomain.com

# Or check with online tools
# https://www.whatsmydns.net/
```

### Step 3: Configure Domain with Script

**Option 1: During deployment** - The deployment script will prompt you

**Option 2: After deployment** - Use the domain configuration script:

```bash
cd ~/wewake-agentstudio

# Make script executable
chmod +x configure_domain.sh

# Run with your domain
./configure_domain.sh yourdomain.com your-email@example.com
```

The script will:
1. ✅ Update Nginx configuration
2. ✅ Optionally set up SSL certificate
3. ✅ Update CORS settings
4. ✅ Rebuild frontend with correct API URL
5. ✅ Restart application

### Step 4: Verify Domain Configuration

```bash
# Test HTTP access
curl -I http://yourdomain.com

# Test health endpoint
curl http://yourdomain.com/health
```

---

## SSL Certificate Setup

### Automatic Setup (Recommended)

The `configure_domain.sh` script includes SSL setup. If you skipped it:

```bash
# Install certificate
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com

# Follow the prompts
```

### Manual Setup

```bash
# Install Certbot (if not already installed)
sudo yum install certbot python3-certbot-nginx -y

# Obtain certificate
sudo certbot --nginx -d yourdomain.com

# When prompted:
# - Enter email address
# - Agree to terms of service
# - Choose to redirect HTTP to HTTPS (recommended)
```

### Configure Auto-Renewal

```bash
# Test renewal
sudo certbot renew --dry-run

# Set up auto-renewal cron job
sudo crontab -e

# Add this line:
0 12 * * * /usr/bin/certbot renew --quiet --post-hook "systemctl reload nginx"
```

### Update Application for HTTPS

After SSL is configured:

```bash
cd ~/wewake-agentstudio/backend

# Update CORS in .env
nano .env
# Change: CORS_ORIGINS=https://yourdomain.com,http://yourdomain.com

# Update frontend
cd ~/wewake-agentstudio/frontend
echo "REACT_APP_API_URL=https://yourdomain.com" > .env.production

# Rebuild frontend
npm run build

# Restart backend
pm2 restart wewake-backend
```

---

## Post-Deployment

### Verify Everything Works

1. **Check Application Status**
   ```bash
   pm2 status
   sudo systemctl status nginx
   ```

2. **Test All Endpoints**
   ```bash
   # Health check
   curl https://yourdomain.com/health
   
   # API info
   curl https://yourdomain.com/api/public/info
   
   # Metrics
   curl https://yourdomain.com/api/public/metrics
   ```

3. **Test in Browser**
   - Visit `https://yourdomain.com`
   - Create a test agent
   - Create a test workflow
   - Check all features work

### Configure Monitoring

```bash
# View real-time logs
pm2 logs wewake-backend

# View Nginx logs
sudo tail -f /var/log/nginx/wewake-error.log
sudo tail -f /var/log/nginx/wewake-access.log

# Monitor system resources
htop
```

### Set Up Backups

**DynamoDB Backups:**

1. Go to **DynamoDB → Tables**
2. Select each table
3. Click **Backups** tab
4. Enable **Point-in-time recovery**

**Application Backups:**

```bash
# Create backup script
cat > ~/backup.sh << 'EOF'
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="$HOME/backups"
mkdir -p $BACKUP_DIR

# Backup environment files
tar -czf $BACKUP_DIR/env_$DATE.tar.gz -C ~/wewake-agentstudio/backend .env
tar -czf $BACKUP_DIR/frontend_env_$DATE.tar.gz -C ~/wewake-agentstudio/frontend .env.production

# Keep only last 7 days of backups
find $BACKUP_DIR -name "*.tar.gz" -mtime +7 -delete

echo "Backup completed: $DATE"
EOF

chmod +x ~/backup.sh

# Add to crontab for daily backups
(crontab -l 2>/dev/null; echo "0 2 * * * ~/backup.sh") | crontab -
```

---

## Maintenance

### Updating the Application

```bash
cd ~/wewake-agentstudio

# Pull latest changes
git pull origin main

# Update backend
cd backend
source venv/bin/activate
pip install -r requirements.txt
deactivate

# Update frontend
cd ../frontend
npm install
npm run build

# Restart application
pm2 restart wewake-backend

# Verify
pm2 status
```

### Restart Services

```bash
# Restart backend
pm2 restart wewake-backend

# Restart Nginx
sudo systemctl restart nginx

# Restart all services
pm2 restart all
sudo systemctl restart nginx
```

### View Logs

```bash
# Application logs
pm2 logs wewake-backend

# Nginx access logs
sudo tail -f /var/log/nginx/wewake-access.log

# Nginx error logs
sudo tail -f /var/log/nginx/wewake-error.log

# System logs
sudo journalctl -u nginx -f
```

### Monitor Performance

```bash
# System resources
htop

# Disk usage
df -h

# PM2 monitoring
pm2 monit

# Network connections
sudo netstat -tlnp
```

---

## Troubleshooting

### Application Not Accessible

**Problem**: Can't access application via domain or IP

**Solutions**:

1. Check security group allows HTTP/HTTPS:
   ```bash
   # In AWS Console: EC2 → Security Groups → Check inbound rules
   ```

2. Check Nginx is running:
   ```bash
   sudo systemctl status nginx
   sudo systemctl start nginx
   ```

3. Check PM2 backend is running:
   ```bash
   pm2 status
   pm2 restart wewake-backend
   ```

4. Check firewall:
   ```bash
   sudo iptables -L
   ```

### SSL Certificate Issues

**Problem**: SSL certificate not working

**Solutions**:

1. Check DNS is properly configured:
   ```bash
   dig yourdomain.com
   ```

2. Test certificate:
   ```bash
   sudo certbot certificates
   ```

3. Renew certificate manually:
   ```bash
   sudo certbot renew
   ```

4. Check Nginx configuration:
   ```bash
   sudo nginx -t
   sudo systemctl reload nginx
   ```

### CORS Errors

**Problem**: CORS errors in browser console

**Solutions**:

1. Check CORS configuration in backend `.env`:
   ```bash
   cat ~/wewake-agentstudio/backend/.env | grep CORS
   ```

2. Update CORS to include your domain:
   ```bash
   cd ~/wewake-agentstudio/backend
   nano .env
   # Update: CORS_ORIGINS=https://yourdomain.com,http://localhost:3000
   ```

3. Restart backend:
   ```bash
   pm2 restart wewake-backend
   ```

### Backend Crashes

**Problem**: Backend keeps restarting or crashing

**Solutions**:

1. Check logs:
   ```bash
   pm2 logs wewake-backend
   cat ~/wewake-agentstudio/backend/logs/error.log
   ```

2. Check memory usage:
   ```bash
   free -h
   pm2 monit
   ```

3. Increase memory limit in PM2:
   ```bash
   cd ~/wewake-agentstudio/backend
   nano ecosystem.config.js
   # Change: max_memory_restart: '2G'
   pm2 restart wewake-backend
   ```

4. Check AWS credentials:
   ```bash
   cd ~/wewake-agentstudio/backend
   source venv/bin/activate
   python -c "import boto3; print(boto3.client('dynamodb').list_tables())"
   ```

### DynamoDB Access Issues

**Problem**: Can't access DynamoDB tables

**Solutions**:

1. Verify AWS credentials:
   ```bash
   cat ~/wewake-agentstudio/backend/.env | grep AWS
   ```

2. Check IAM permissions - Ensure your IAM user has:
   - `dynamodb:PutItem`
   - `dynamodb:GetItem`
   - `dynamodb:Query`
   - `dynamodb:Scan`
   - `dynamodb:UpdateItem`
   - `dynamodb:DeleteItem`

3. Test connection:
   ```bash
   cd ~/wewake-agentstudio/backend
   source venv/bin/activate
   python
   >>> import boto3
   >>> dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
   >>> list(dynamodb.tables.all())
   ```

### Frontend Build Fails

**Problem**: Frontend build fails

**Solutions**:

1. Clear node_modules and reinstall:
   ```bash
   cd ~/wewake-agentstudio/frontend
   rm -rf node_modules package-lock.json
   npm install
   npm run build
   ```

2. Check Node.js version:
   ```bash
   node --version  # Should be 16+ or 18+
   ```

3. Increase Node.js memory:
   ```bash
   export NODE_OPTIONS=--max_old_space_size=4096
   npm run build
   ```

### High Memory Usage

**Problem**: EC2 instance running out of memory

**Solutions**:

1. Check what's using memory:
   ```bash
   htop
   ps aux --sort=-%mem | head
   ```

2. Reduce PM2 workers:
   ```bash
   cd ~/wewake-agentstudio/backend
   nano ecosystem.config.js
   # Change: args: '--workers 2 ...'  (reduce from 4)
   pm2 restart wewake-backend
   ```

3. Add swap space:
   ```bash
   sudo dd if=/dev/zero of=/swapfile bs=128M count=16
   sudo chmod 600 /swapfile
   sudo mkswap /swapfile
   sudo swapon /swapfile
   # Make permanent
   echo '/swapfile swap swap defaults 0 0' | sudo tee -a /etc/fstab
   ```

---

## Useful Commands Reference

### PM2 Commands

```bash
pm2 status                    # Check application status
pm2 logs wewake-backend      # View logs
pm2 restart wewake-backend   # Restart application
pm2 stop wewake-backend      # Stop application
pm2 start wewake-backend     # Start application
pm2 monit                    # Monitor resources
pm2 save                     # Save current process list
pm2 startup                  # Enable auto-start on boot
```

### Nginx Commands

```bash
sudo systemctl status nginx        # Check status
sudo systemctl start nginx         # Start Nginx
sudo systemctl stop nginx          # Stop Nginx
sudo systemctl restart nginx       # Restart Nginx
sudo systemctl reload nginx        # Reload config
sudo nginx -t                      # Test configuration
```

### SSL/Certbot Commands

```bash
sudo certbot certificates          # List certificates
sudo certbot renew                 # Renew certificates
sudo certbot renew --dry-run      # Test renewal
sudo certbot delete               # Delete certificate
```

### System Commands

```bash
df -h                             # Check disk space
free -h                           # Check memory
htop                              # System monitor
sudo systemctl status             # All services status
journalctl -u nginx -f           # Follow Nginx logs
```

---

## Security Best Practices

1. **Keep Software Updated**
   ```bash
   sudo yum update -y
   ```

2. **Use Strong Secrets**
   - Generate strong SECRET_KEY in .env
   - Use AWS Secrets Manager for production

3. **Restrict SSH Access**
   - Only allow your IP in security group
   - Use SSH key authentication only

4. **Enable Firewall**
   ```bash
   sudo systemctl enable firewalld
   sudo systemctl start firewalld
   ```

5. **Regular Backups**
   - Enable DynamoDB point-in-time recovery
   - Back up .env files securely

6. **Monitor Logs**
   - Regularly check application and access logs
   - Set up CloudWatch alerts

7. **Use HTTPS Only**
   - Force HTTPS redirect in Nginx
   - Enable HSTS headers

---

## Performance Optimization

### Nginx Caching

```nginx
# Add to nginx config
proxy_cache_path /var/cache/nginx levels=1:2 keys_zone=api_cache:10m max_size=1g inactive=60m;

location /api/ {
    proxy_cache api_cache;
    proxy_cache_valid 200 5m;
    # ... rest of config
}
```

### Frontend Optimization

```bash
# Enable production build optimizations
cd ~/wewake-agentstudio/frontend
GENERATE_SOURCEMAP=false npm run build
```

### Database Optimization

- Enable DynamoDB auto-scaling
- Use appropriate read/write capacity
- Implement caching for frequent queries

---

## Support and Resources

- **Documentation**: See README.md
- **Issues**: GitHub Issues
- **AWS Support**: https://console.aws.amazon.com/support/
- **Nginx Docs**: https://nginx.org/en/docs/
- **PM2 Docs**: https://pm2.keymetrics.io/docs/

---

## Conclusion

Your WeWake Agent Studio should now be fully deployed and accessible via your custom domain with SSL encryption. For any issues, refer to the troubleshooting section or check the application logs.

**Next Steps:**
- Set up monitoring and alerts
- Configure automated backups
- Implement CI/CD pipeline
- Scale horizontally as needed

---

**Last Updated**: 2025-10-24
**Version**: 1.0.0

