# WeWake Agent Studio - EC2 Deployment Quick Start

**🚀 Fast-track guide to deploy your application to EC2 with custom domain**

## Overview

This guide will help you deploy WeWake Agent Studio to AWS EC2 in ~30 minutes.

---

## Prerequisites Checklist

- [ ] AWS Account with EC2 access
- [ ] AWS IAM credentials (Access Key + Secret Key)
- [ ] Custom domain name (optional but recommended)
- [ ] SSH client on your computer
- [ ] EC2 key pair (.pem file)

---

## Quick Start Steps

### 1️⃣ Launch EC2 Instance (5 minutes)

**AWS Console → EC2 → Launch Instance**

| Setting | Value |
|---------|-------|
| **Name** | `wewake-agent-studio` |
| **AMI** | Amazon Linux 2023 |
| **Instance Type** | t3.medium (or t3.large for production) |
| **Key Pair** | Create new or select existing |
| **Storage** | 20-30 GB gp3 |

**Security Group Rules:**
```
SSH (22)    → Your IP only
HTTP (80)   → 0.0.0.0/0
HTTPS (443) → 0.0.0.0/0
```

**Important**: After launch, optionally allocate an **Elastic IP** for a permanent IP address.

---

### 2️⃣ Connect to EC2 (2 minutes)

```bash
# Set correct permissions on your key file
chmod 400 your-key.pem

# Connect via SSH
ssh -i your-key.pem ec2-user@YOUR_EC2_IP
```

---

### 3️⃣ Clone Repository (1 minute)

```bash
# Install git
sudo yum install git -y

# Clone your repository
git clone https://github.com/yourusername/wewake-agentstudio.git
cd wewake-agentstudio
```

---

### 4️⃣ Run Deployment Script (15 minutes)

```bash
# Make script executable
chmod +x deploy_ec2_production.sh

# Run deployment
./deploy_ec2_production.sh
```

**The script will:**
- ✅ Install Python 3.11, Node.js 18, Nginx, PM2
- ✅ Set up backend with virtual environment
- ✅ Build React frontend for production
- ✅ Configure Nginx web server
- ✅ Set up PM2 process manager
- ✅ Start the application

**When prompted:**
1. Press `n` for domain setup (we'll do this next)
2. Update `.env` file with AWS credentials

---

### 5️⃣ Configure AWS Credentials (2 minutes)

```bash
cd ~/wewake-agentstudio/backend
nano .env
```

Update these values:
```bash
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=YOUR_ACTUAL_KEY
AWS_SECRET_ACCESS_KEY=YOUR_ACTUAL_SECRET
```

**Save:** `Ctrl+X`, then `Y`, then `Enter`

---

### 6️⃣ Create DynamoDB Tables (2 minutes)

```bash
cd ~/wewake-agentstudio/backend
source venv/bin/activate
python deploy_tables.py create
deactivate
```

**Restart application:**
```bash
pm2 restart wewake-backend
```

---

### 7️⃣ Verify Deployment (1 minute)

```bash
# Check status
./check_deployment_status.sh
```

**Test in browser:**
```
http://YOUR_EC2_IP
```

You should see the WeWake Agent Studio homepage! 🎉

---

## Configure Custom Domain (Optional - 10 minutes)

### Step 1: Configure DNS

**Go to your domain registrar** (Route 53, GoDaddy, Namecheap, etc.)

**Create A Record:**
```
Type:  A
Name:  @ (or subdomain like 'app')
Value: YOUR_EC2_IP
TTL:   300
```

### Step 2: Run Domain Configuration Script

```bash
cd ~/wewake-agentstudio

# Run the configuration script
./configure_domain.sh yourdomain.com your-email@example.com
```

**The script will:**
1. ✅ Update Nginx with your domain
2. ✅ Set up SSL certificate (Let's Encrypt)
3. ✅ Update CORS settings
4. ✅ Rebuild frontend with HTTPS
5. ✅ Restart application

**When prompted:**
- Confirm you want SSL: `y`
- Wait for SSL certificate installation
- Confirm certificate setup

### Step 3: Test Your Domain

```
https://yourdomain.com
```

Your application should now be live with SSL! 🔒

---

## Post-Deployment Checklist

- [ ] Application accessible via domain
- [ ] SSL certificate working (HTTPS)
- [ ] Can create agents
- [ ] Can create workflows
- [ ] Backend health check responding: `https://yourdomain.com/health`

---

## Common Commands

### Check Application Status
```bash
pm2 status                    # PM2 process status
sudo systemctl status nginx   # Nginx status
./check_deployment_status.sh  # Full system check
```

### View Logs
```bash
pm2 logs wewake-backend                        # Backend logs
sudo tail -f /var/log/nginx/wewake-error.log  # Nginx errors
sudo tail -f /var/log/nginx/wewake-access.log # Access logs
```

### Restart Services
```bash
pm2 restart wewake-backend    # Restart backend
sudo systemctl reload nginx   # Reload Nginx
```

### Update Application
```bash
cd ~/wewake-agentstudio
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

# Restart
pm2 restart wewake-backend
```

---

## Troubleshooting

### Can't access application

**Check security group:**
- Ensure ports 80 and 443 are open to 0.0.0.0/0
- Go to AWS Console → EC2 → Security Groups

**Check services:**
```bash
pm2 status                     # Should show "online"
sudo systemctl status nginx    # Should show "active (running)"
```

### SSL certificate failed

**Ensure DNS is configured:**
```bash
dig yourdomain.com             # Should show your EC2 IP
```

**Wait for DNS propagation** (5 min - 48 hours)

**Try again:**
```bash
sudo certbot --nginx -d yourdomain.com
```

### CORS errors in browser

**Update backend .env:**
```bash
cd ~/wewake-agentstudio/backend
nano .env
# Update: CORS_ORIGINS=https://yourdomain.com,http://localhost:3000
pm2 restart wewake-backend
```

### Backend keeps crashing

**Check logs:**
```bash
pm2 logs wewake-backend
```

**Common issues:**
- AWS credentials invalid → Update `.env`
- DynamoDB tables missing → Run `python deploy_tables.py create`
- Memory issues → Upgrade to t3.large instance

---

## File Locations Reference

```
~/wewake-agentstudio/
├── backend/
│   ├── .env                          # AWS credentials & config
│   ├── venv/                         # Python virtual environment
│   ├── logs/                         # Application logs
│   └── ecosystem.config.js           # PM2 configuration
├── frontend/
│   ├── build/                        # Production build
│   └── .env.production              # Frontend config
└── deployment scripts...

/etc/nginx/conf.d/
└── wewake-agentstudio.conf          # Nginx configuration

/var/log/nginx/
├── wewake-access.log                # Access logs
└── wewake-error.log                 # Error logs
```

---

## Architecture Overview

```
Internet
    ↓
[ AWS Security Group ]
    ↓
[ EC2 Instance ]
    ↓
[ Nginx :80/:443 ] → SSL/Reverse Proxy
    ↓
    ├─→ [ React App (Static Files) ]
    └─→ [ Flask API :5001 via PM2 ]
            ↓
        [ AWS DynamoDB ]
```

---

## Security Best Practices

1. **Change default credentials** in `.env`
2. **Restrict SSH** to your IP only
3. **Use HTTPS** for production
4. **Enable DynamoDB backups**
5. **Keep system updated**: `sudo yum update -y`
6. **Monitor logs regularly**

---

## Next Steps

### Enable Monitoring
- Set up CloudWatch logs
- Configure PM2 monitoring
- Set up uptime alerts

### Performance Optimization
- Enable Nginx caching
- Configure CDN (CloudFront)
- Implement rate limiting

### Scaling
- Add load balancer
- Auto-scaling groups
- Multi-region deployment

---

## Support Resources

| Resource | Link |
|----------|------|
| **Full Guide** | `PRODUCTION_DEPLOYMENT_GUIDE.md` |
| **Status Check** | `./check_deployment_status.sh` |
| **Domain Setup** | `./configure_domain.sh` |
| **AWS EC2 Docs** | https://docs.aws.amazon.com/ec2/ |
| **Nginx Docs** | https://nginx.org/en/docs/ |
| **PM2 Docs** | https://pm2.keymetrics.io/docs/ |

---

## Quick Reference Card

### Essential URLs
```
Application:  https://yourdomain.com
Health:       https://yourdomain.com/health
API Info:     https://yourdomain.com/api/public/info
```

### Essential Commands
```bash
# Status
pm2 status && sudo systemctl status nginx

# Logs
pm2 logs wewake-backend

# Restart
pm2 restart wewake-backend && sudo systemctl reload nginx

# Full Check
./check_deployment_status.sh
```

### AWS IAM Permissions Required
- EC2 full access (or launch instances)
- DynamoDB full access
- Route 53 (if using AWS DNS)

---

**🎉 That's it! Your WeWake Agent Studio should now be running on EC2 with a custom domain and SSL encryption.**

For detailed troubleshooting and advanced configuration, see `PRODUCTION_DEPLOYMENT_GUIDE.md`.

---

**Version:** 1.0.0  
**Last Updated:** 2025-10-24

