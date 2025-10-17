# Deployment Guide

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Environment Setup](#environment-setup)
3. [Local Deployment](#local-deployment)
4. [Docker Deployment](#docker-deployment)
5. [Cloud Deployment](#cloud-deployment)
6. [Production Checklist](#production-checklist)
7. [Monitoring](#monitoring)
8. [Backup & Recovery](#backup--recovery)

## Prerequisites

### Required Software

- Python 3.11+
- PostgreSQL 15+
- Redis 7+
- Docker & Docker Compose (for containerized deployment)
- Git

### Required Accounts (for cloud deployment)

- Cloud provider account (AWS, GCP, Azure, etc.)
- Email service account (for password reset)
- Monitoring service account (optional)

## Environment Setup

### 1. Clone Repository

```bash
git clone <repository-url>
cd user-management-api
```

### 2. Environment Variables

Create a `.env` file based on `.env.example`:

```bash
cp .env.example .env
```

**Critical variables to configure**:

```env
# Database
DATABASE_URL=postgresql+asyncpg://user:password@host:5432/dbname

# Security (MUST CHANGE IN PRODUCTION)
SECRET_KEY=<generate-strong-random-key>

# Email
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password

# Production Settings
ENV=production
DEBUG=False
```

### 3. Generate Secret Key

```python
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

## Local Deployment

### Without Docker

1. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Start PostgreSQL and Redis**
   ```bash
   # Using Docker
   docker run -d -p 5432:5432 -e POSTGRES_PASSWORD=postgres postgres:15-alpine
   docker run -d -p 6379:6379 redis:7-alpine
   
   # Or install locally and start services
   ```

4. **Run migrations**
   ```bash
   alembic upgrade head
   ```

5. **Start application**
   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port 8000
   ```

### With Make

```bash
make install
make migrate
make run
```

## Docker Deployment

### Development

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f api

# Stop services
docker-compose down
```

### Production

1. **Build production image**
   ```bash
   docker build -t user-management-api:latest .
   ```

2. **Run with docker-compose**
   ```bash
   docker-compose -f docker-compose.prod.yml up -d
   ```

3. **Check health**
   ```bash
   curl http://localhost:8000/api/v1/health
   ```

## Cloud Deployment

### AWS ECS

1. **Create ECR Repository**
   ```bash
   aws ecr create-repository --repository-name user-management-api
   ```

2. **Build and push image**
   ```bash
   # Login to ECR
   aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com
   
   # Build and tag
   docker build -t user-management-api .
   docker tag user-management-api:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/user-management-api:latest
   
   # Push
   docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/user-management-api:latest
   ```

3. **Create ECS Task Definition**
   - Configure container with environment variables
   - Set up RDS PostgreSQL instance
   - Set up ElastiCache Redis instance
   - Configure Application Load Balancer
   - Set up auto-scaling

4. **Deploy to ECS**
   ```bash
   aws ecs update-service --cluster <cluster> --service <service> --force-new-deployment
   ```

### Google Cloud Run

1. **Build and push to GCR**
   ```bash
   gcloud builds submit --tag gcr.io/<project-id>/user-management-api
   ```

2. **Deploy to Cloud Run**
   ```bash
   gcloud run deploy user-management-api \
     --image gcr.io/<project-id>/user-management-api \
     --platform managed \
     --region us-central1 \
     --allow-unauthenticated \
     --set-env-vars DATABASE_URL=$DATABASE_URL,REDIS_URL=$REDIS_URL,SECRET_KEY=$SECRET_KEY
   ```

### Heroku

1. **Create Heroku app**
   ```bash
   heroku create user-management-api
   ```

2. **Add PostgreSQL and Redis**
   ```bash
   heroku addons:create heroku-postgresql:hobby-dev
   heroku addons:create heroku-redis:hobby-dev
   ```

3. **Set environment variables**
   ```bash
   heroku config:set SECRET_KEY=<your-secret-key>
   heroku config:set ENV=production
   heroku config:set DEBUG=False
   ```

4. **Deploy**
   ```bash
   git push heroku main
   ```

5. **Run migrations**
   ```bash
   heroku run alembic upgrade head
   ```

### DigitalOcean App Platform

1. **Create app.yaml**
   ```yaml
   name: user-management-api
   services:
   - name: api
     github:
       repo: <your-repo>
       branch: main
     build_command: pip install -r requirements.txt
     run_command: uvicorn app.main:app --host 0.0.0.0 --port 8080
     envs:
     - key: DATABASE_URL
       value: ${db.DATABASE_URL}
     - key: SECRET_KEY
       value: ${SECRET_KEY}
   databases:
   - name: db
     engine: PG
     version: "15"
   ```

2. **Deploy**
   ```bash
   doctl apps create --spec app.yaml
   ```

## Production Checklist

### Security

- [ ] Change default `SECRET_KEY` to a strong random value
- [ ] Set `DEBUG=False`
- [ ] Configure `ALLOWED_ORIGINS` for CORS
- [ ] Enable HTTPS/TLS
- [ ] Set up firewall rules
- [ ] Enable rate limiting
- [ ] Review and update security headers
- [ ] Set up SSL certificates
- [ ] Configure security groups/network policies

### Database

- [ ] Use managed database service (RDS, Cloud SQL, etc.)
- [ ] Enable automated backups
- [ ] Set up read replicas (if needed)
- [ ] Configure connection pooling
- [ ] Enable database encryption at rest
- [ ] Set up monitoring and alerts

### Application

- [ ] Set `ENV=production`
- [ ] Configure logging level appropriately
- [ ] Set up log aggregation (CloudWatch, Stackdriver, etc.)
- [ ] Enable health checks
- [ ] Configure auto-scaling
- [ ] Set up monitoring and alerts
- [ ] Configure CDN (if needed)

### Email

- [ ] Configure SMTP settings
- [ ] Set up email service (SendGrid, AWS SES, etc.)
- [ ] Test password reset emails
- [ ] Set up email templates

### Redis

- [ ] Use managed Redis service
- [ ] Enable persistence (if needed)
- [ ] Configure eviction policy
- [ ] Set up monitoring

### CI/CD

- [ ] Set up automated testing
- [ ] Configure deployment pipeline
- [ ] Set up staging environment
- [ ] Configure rollback strategy
- [ ] Set up deployment notifications

## Monitoring

### Application Monitoring

**Recommended Tools**:
- Sentry (Error tracking)
- DataDog (APM)
- New Relic (Performance monitoring)
- Prometheus + Grafana (Metrics)

**Key Metrics to Monitor**:
- Request rate (requests/second)
- Response time (p50, p95, p99)
- Error rate
- Database query time
- Cache hit rate
- Memory usage
- CPU usage

### Health Checks

```bash
# Application health
curl http://localhost:8000/api/v1/health

# Database connectivity
curl http://localhost:8000/api/v1/health/db

# Redis connectivity
curl http://localhost:8000/api/v1/health/redis
```

### Logging

**Log Aggregation**:
```bash
# CloudWatch
aws logs tail /aws/ecs/user-management-api --follow

# DigitalOcean
doctl apps logs <app-id> --follow

# Heroku
heroku logs --tail
```

## Backup & Recovery

### Database Backup

**Automated Backups**:
```bash
# PostgreSQL
pg_dump -h localhost -U postgres -d userdb > backup_$(date +%Y%m%d).sql

# Restore
psql -h localhost -U postgres -d userdb < backup_20250101.sql
```

**Managed Service Backups**:
- AWS RDS: Automated backups with point-in-time recovery
- Google Cloud SQL: Automated backups and snapshots
- DigitalOcean: Automated daily backups

### Disaster Recovery

1. **Regular Testing**
   - Test backup restoration monthly
   - Document recovery procedures
   - Practice failover scenarios

2. **Recovery Time Objective (RTO)**
   - Target: < 1 hour for critical issues
   - Document recovery steps
   - Keep emergency contact list

3. **Recovery Point Objective (RPO)**
   - Target: < 15 minutes of data loss
   - Configure appropriate backup frequency
   - Enable transaction logs

## Scaling

### Horizontal Scaling

```bash
# Docker Swarm
docker service scale user-management-api=5

# Kubernetes
kubectl scale deployment user-management-api --replicas=5

# AWS ECS
aws ecs update-service --cluster <cluster> --service <service> --desired-count 5
```

### Auto-scaling

**AWS ECS**:
```bash
aws application-autoscaling register-scalable-target \
  --service-namespace ecs \
  --scalable-dimension ecs:service:DesiredCount \
  --resource-id service/<cluster>/<service> \
  --min-capacity 2 \
  --max-capacity 10
```

**Kubernetes HPA**:
```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: user-management-api
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: user-management-api
  minReplicas: 2
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
```

## Troubleshooting

### Common Issues

1. **Database Connection Errors**
   - Check DATABASE_URL
   - Verify network connectivity
   - Check database credentials
   - Verify database is running

2. **Redis Connection Errors**
   - Check REDIS_URL
   - Verify Redis is running
   - Check network connectivity

3. **Authentication Errors**
   - Verify SECRET_KEY is set
   - Check token expiration settings
   - Verify user exists and is active

4. **Performance Issues**
   - Check database query performance
   - Review cache hit rates
   - Check application logs
   - Monitor resource usage

### Debug Mode

```bash
# Enable debug mode temporarily
DEBUG=True uvicorn app.main:app --reload

# View detailed logs
LOG_LEVEL=DEBUG uvicorn app.main:app
```

## Support

For deployment issues:
1. Check application logs
2. Review configuration
3. Consult documentation
4. Contact support team

---

**Last Updated**: 2025-10-17  
**Version**: 1.0.0
