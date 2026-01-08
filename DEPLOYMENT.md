# Chanakya - Deployment Guide

## 🐳 Docker Deployment

### Quick Start with Docker Compose

1. **Prerequisites**:
   - Docker Desktop installed
   - API keys ready

2. **Setup**:
```bash
# Clone repository
cd Skill-Marg

# Create .env file
copy .env.example .env
# Edit .env with your API keys

# Build and run
docker-compose up -d
```

3. **Access**:
   - API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

4. **Initialize Database**:
```bash
docker-compose exec chanakya-api python scripts/init_db.py
docker-compose exec chanakya-api python scripts/populate_kb.py
```

5. **View Logs**:
```bash
docker-compose logs -f chanakya-api
```

6. **Stop Services**:
```bash
docker-compose down
```

## ☁️ Cloud Deployment

### Deploy to Azure

#### Using Azure App Service

1. **Create Azure Resources**:
```bash
# Login to Azure
az login

# Create resource group
az group create --name chanakya-rg --location eastus

# Create MySQL server
az mysql flexible-server create \
  --resource-group chanakya-rg \
  --name chanakya-mysql \
  --admin-user chanakya \
  --admin-password YourPassword123! \
  --sku-name Standard_B1ms

# Create database
az mysql flexible-server db create \
  --resource-group chanakya-rg \
  --server-name chanakya-mysql \
  --database-name chanakya_db

# Create App Service Plan
az appservice plan create \
  --name chanakya-plan \
  --resource-group chanakya-rg \
  --sku B2 \
  --is-linux

# Create Web App
az webapp create \
  --resource-group chanakya-rg \
  --plan chanakya-plan \
  --name chanakya-api \
  --runtime "PYTHON:3.10"
```

2. **Configure App Settings**:
```bash
az webapp config appsettings set \
  --resource-group chanakya-rg \
  --name chanakya-api \
  --settings \
    DB_HOST="chanakya-mysql.mysql.database.azure.com" \
    DB_USER="chanakya" \
    DB_PASSWORD="YourPassword123!" \
    DB_NAME="chanakya_db" \
    GEMINI_API_KEY="your_key" \
    ELEVENLABS_API_KEY="your_key"
```

3. **Deploy Code**:
```bash
# Using Azure CLI
az webapp up \
  --resource-group chanakya-rg \
  --name chanakya-api \
  --runtime PYTHON:3.10 \
  --sku B2
```

#### Using Azure Container Instances

1. **Build and Push Docker Image**:
```bash
# Build image
docker build -t chanakya:latest .

# Tag for Azure Container Registry
az acr create --resource-group chanakya-rg --name chanakyaacr --sku Basic
az acr login --name chanakyaacr
docker tag chanakya:latest chanakyaacr.azurecr.io/chanakya:latest
docker push chanakyaacr.azurecr.io/chanakya:latest
```

2. **Deploy Container**:
```bash
az container create \
  --resource-group chanakya-rg \
  --name chanakya-api \
  --image chanakyaacr.azurecr.io/chanakya:latest \
  --cpu 2 \
  --memory 4 \
  --registry-login-server chanakyaacr.azurecr.io \
  --registry-username $(az acr credential show --name chanakyaacr --query username -o tsv) \
  --registry-password $(az acr credential show --name chanakyaacr --query passwords[0].value -o tsv) \
  --ports 8000 \
  --dns-name-label chanakya-api \
  --environment-variables \
    GEMINI_API_KEY="your_key" \
    ELEVENLABS_API_KEY="your_key"
```

### Deploy to AWS

#### Using AWS Elastic Beanstalk

1. **Install EB CLI**:
```bash
pip install awsebcli
```

2. **Initialize and Deploy**:
```bash
# Initialize
eb init -p python-3.10 chanakya-api

# Create environment
eb create chanakya-env

# Set environment variables
eb setenv \
  GEMINI_API_KEY="your_key" \
  ELEVENLABS_API_KEY="your_key" \
  DB_HOST="your-rds-endpoint"

# Deploy
eb deploy

# Open in browser
eb open
```

#### Using AWS ECS (Fargate)

1. **Create ECS Cluster**:
```bash
aws ecs create-cluster --cluster-name chanakya-cluster
```

2. **Push Docker Image to ECR**:
```bash
# Create repository
aws ecr create-repository --repository-name chanakya

# Login to ECR
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin YOUR_ACCOUNT.dkr.ecr.us-east-1.amazonaws.com

# Tag and push
docker tag chanakya:latest YOUR_ACCOUNT.dkr.ecr.us-east-1.amazonaws.com/chanakya:latest
docker push YOUR_ACCOUNT.dkr.ecr.us-east-1.amazonaws.com/chanakya:latest
```

3. **Create Task Definition and Service** (use AWS Console or CloudFormation)

### Deploy to Google Cloud Platform

#### Using Cloud Run

1. **Build and Deploy**:
```bash
# Set project
gcloud config set project YOUR_PROJECT_ID

# Build image
gcloud builds submit --tag gcr.io/YOUR_PROJECT_ID/chanakya

# Deploy to Cloud Run
gcloud run deploy chanakya \
  --image gcr.io/YOUR_PROJECT_ID/chanakya \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars GEMINI_API_KEY="your_key",ELEVENLABS_API_KEY="your_key"
```

## 🔒 Security Best Practices

### 1. Environment Variables
- Never commit `.env` file
- Use secrets management (Azure Key Vault, AWS Secrets Manager)
- Rotate API keys regularly

### 2. Database Security
- Use SSL/TLS connections
- Enable firewall rules
- Use strong passwords
- Regular backups

### 3. API Security
- Implement rate limiting
- Add authentication (JWT)
- Use HTTPS only
- Enable CORS properly

### 4. Application Security
```python
# Add to main.py for production
from fastapi.middleware.trustedhost import TrustedHostMiddleware

app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["yourdomain.com", "*.yourdomain.com"]
)
```

## 📊 Monitoring & Logging

### Application Insights (Azure)

```python
# Install
pip install opencensus-ext-azure

# Add to main.py
from opencensus.ext.azure.log_exporter import AzureLogHandler

logger.add(
    AzureLogHandler(
        connection_string='InstrumentationKey=your-key'
    )
)
```

### CloudWatch (AWS)

```python
# Install
pip install watchtower

# Add to main.py
import watchtower

logger.add(
    watchtower.CloudWatchLogHandler(),
    format="{time} {level} {message}"
)
```

## 🚀 Performance Optimization

### 1. Caching with Redis

```python
# Install
pip install redis

# Add to config.py
REDIS_URL = "redis://localhost:6379"

# Use in services
import redis
cache = redis.from_url(REDIS_URL)
```

### 2. Load Balancing

Configure load balancer for multiple instances:
- Azure: Application Gateway
- AWS: Application Load Balancer
- GCP: Cloud Load Balancing

### 3. Database Connection Pooling

Already configured in SQLAlchemy:
```python
engine = create_engine(
    DATABASE_URL,
    pool_size=10,
    max_overflow=20
)
```

## 📈 Scaling Strategies

### Horizontal Scaling
- Multiple container instances
- Auto-scaling based on CPU/memory
- Load balancer distribution

### Vertical Scaling
- Increase container resources
- Upgrade database tier
- Use faster storage

### Database Scaling
- Read replicas for queries
- Sharding for large datasets
- Caching frequently accessed data

## 🔄 CI/CD Pipeline

### GitHub Actions

Create `.github/workflows/deploy.yml`:

```yaml
name: Deploy Chanakya

on:
  push:
    branches: [ main ]

jobs:
  deploy:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v2
    
    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: 3.10
    
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
    
    - name: Run tests
      run: |
        python scripts/test_components.py
    
    - name: Build Docker image
      run: |
        docker build -t chanakya:${{ github.sha }} .
    
    - name: Deploy to Azure
      run: |
        # Add Azure deployment commands
```

## 🆘 Troubleshooting Production Issues

### High Memory Usage
- Reduce Whisper model size to "base" or "small"
- Implement pagination for database queries
- Clear conversation history periodically

### Slow Response Times
- Enable caching
- Optimize database queries
- Use CDN for static assets
- Implement async processing

### Database Connection Issues
- Check connection pool settings
- Verify firewall rules
- Monitor connection count
- Implement retry logic

## 📞 Support

For production issues:
1. Check application logs
2. Monitor system metrics
3. Review API error rates
4. Contact cloud provider support

---

**Remember**: Always test in staging environment before production deployment!
