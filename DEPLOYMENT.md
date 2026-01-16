# Deployment Guide

Production deployment strategies, Docker configurations, and cloud deployment options.

## 🚀 Production Deployment Overview

The E-Commerce Data Pipeline can be deployed in multiple environments from single-machine setups to distributed cloud architectures.

## 🐳 Docker Deployment

### Basic Docker Setup

#### Dockerfile
```dockerfile
FROM python:3.11-slim as builder

# Install build dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --user --no-cache-dir -r requirements.txt

# Production image
FROM python:3.11-slim

# Copy installed packages
COPY --from=builder /root/.local /root/.local

# Install runtime dependencies
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy application code
COPY src/ /app/src/
COPY data/ /app/data/

# Set environment variables
ENV PYTHONPATH=/app
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV PATH=/root/.local/bin:$PATH

WORKDIR /app

# Create non-root user
RUN groupadd -r appuser && useradd -r -g appuser appuser
RUN chown -R appuser:appuser /app
USER appuser

# Default command
CMD ["python", "src/main_pipeline.py", "--generate", "--rows", "10000"]
```

#### Docker Compose
```yaml
version: '3.8'

services:
  pipeline:
    build: .
    volumes:
      - ./data:/app/data
      - ./config:/app/config
    environment:
      - CHUNK_SIZE=100000
      - LOG_LEVEL=INFO
      - MEMORY_LIMIT_GB=8
    ports:
      - "8501:8501"  # Streamlit UI
    command: ["streamlit", "run", "src/ui/app.py", "--server.address", "0.0.0.0"]

  worker:
    build: .
    volumes:
      - ./data:/app/data
    environment:
      - CHUNK_SIZE=50000
      - LOG_LEVEL=INFO
    command: ["python", "src/main_pipeline.py", "--generate", "--rows", "1000000"]

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
    depends_on:
      - pipeline
```

### Build and Deploy

```bash
# Build image
docker build -t ecommerce-pipeline .

# Run single container
docker run -p 8501:8501 -v $(pwd)/data:/app/data ecommerce-pipeline

# Use Docker Compose
docker-compose up -d

# Scale workers
docker-compose up --scale worker=3
```

## ☸️ Kubernetes Deployment

### Kubernetes Manifests

#### ConfigMap
```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: pipeline-config
data:
  config.yaml: |
    chunk_size: 100000
    log_level: INFO
    memory_limit_gb: 8
    compression: snappy
    parallel_processing: true
```

#### Deployment
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: ecommerce-pipeline
  labels:
    app: ecommerce-pipeline
spec:
  replicas: 3
  selector:
    matchLabels:
      app: ecommerce-pipeline
  template:
    metadata:
      labels:
        app: ecommerce-pipeline
    spec:
      containers:
      - name: pipeline
        image: ecommerce-pipeline:latest
        ports:
        - containerPort: 8501
        env:
        - name: CHUNK_SIZE
          value: "100000"
        - name: LOG_LEVEL
          value: "INFO"
        resources:
          requests:
            memory: "2Gi"
            cpu: "500m"
          limits:
            memory: "8Gi"
            cpu: "2000m"
        volumeMounts:
        - name: data-volume
          mountPath: /app/data
        - name: config-volume
          mountPath: /app/config
        livenessProbe:
          httpGet:
            path: /health
            port: 8501
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /ready
            port: 8501
          initialDelaySeconds: 5
          periodSeconds: 5
      volumes:
      - name: data-volume
        persistentVolumeClaim:
          claimName: data-pvc
      - name: config-volume
        configMap:
          name: pipeline-config
```

#### Service
```yaml
apiVersion: v1
kind: Service
metadata:
  name: pipeline-service
spec:
  selector:
    app: ecommerce-pipeline
  ports:
    - protocol: TCP
      port: 80
      targetPort: 8501
  type: LoadBalancer
```

#### PersistentVolumeClaim
```yaml
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: data-pvc
spec:
  accessModes:
    - ReadWriteOnce
  resources:
    requests:
      storage: 100Gi
  storageClassName: fast-ssd
```

### Deploy to Kubernetes

```bash
# Apply manifests
kubectl apply -f k8s/

# Check deployment status
kubectl get pods -l app=ecommerce-pipeline

# Scale deployment
kubectl scale deployment ecommerce-pipeline --replicas=5

# View logs
kubectl logs -f deployment/ecommerce-pipeline

# Port forward for local access
kubectl port-forward service/pipeline-service 8501:80
```

## ☁️ Cloud Deployment

### AWS Deployment

#### EC2 Instance Setup
```bash
# Launch EC2 instance (recommended: c5.2xlarge)
aws ec2 run-instances \
  --image-id ami-0abcdef1234567890 \
  --instance-type c5.2xlarge \
  --key-name your-key-pair \
  --security-groups pipeline-sg \
  --user-data file://user-data.sh
```

#### User Data Script
```bash
#!/bin/bash
# user-data.sh
yum update -y
yum install -y docker git

# Start Docker
systemctl start docker
systemctl enable docker
usermod -a -G docker ec2-user

# Install Docker Compose
curl -L "https://github.com/docker/compose/releases/download/v2.20.0/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
chmod +x /usr/local/bin/docker-compose

# Clone and run application
cd /home/ec2-user
git clone https://github.com/your-repo/ecommerce-pipeline.git
cd ecommerce-pipeline
docker-compose up -d
```

#### ECS Task Definition
```json
{
  "family": "ecommerce-pipeline",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "2048",
  "memory": "8192",
  "executionRoleArn": "arn:aws:iam::account:role/ecsTaskExecutionRole",
  "taskRoleArn": "arn:aws:iam::account:role/ecsTaskRole",
  "containerDefinitions": [
    {
      "name": "pipeline",
      "image": "your-repo/ecommerce-pipeline:latest",
      "portMappings": [
        {
          "containerPort": 8501,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {"name": "CHUNK_SIZE", "value": "100000"},
        {"name": "LOG_LEVEL", "value": "INFO"}
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/ecommerce-pipeline",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "ecs"
        }
      }
    }
  ]
}
```

### GCP Deployment

#### Cloud Run
```yaml
apiVersion: serving.knative.dev/v1
kind: Service
metadata:
  name: ecommerce-pipeline
  annotations:
    run.googleapis.com/client-name: gcloud
spec:
  template:
    metadata:
      annotations:
        autoscaling.knative.dev/maxScale: "10"
        run.googleapis.com/memory: "8Gi"
        run.googleapis.com/cpu: "4"
    spec:
      containerConcurrency: 1
      containers:
      - image: gcr.io/project-id/ecommerce-pipeline
        ports:
        - containerPort: 8501
        env:
        - name: CHUNK_SIZE
          value: "100000"
        - name: LOG_LEVEL
          value: "INFO"
        resources:
          limits:
            memory: "8Gi"
            cpu: "4"
```

Deploy to Cloud Run:
```bash
# Build and push image
docker build -t gcr.io/your-project/ecommerce-pipeline .
docker push gcr.io/your-project/ecommerce-pipeline

# Deploy to Cloud Run
gcloud run deploy ecommerce-pipeline \
  --image gcr.io/your-project/ecommerce-pipeline \
  --platform managed \
  --region us-central1 \
  --memory 8Gi \
  --cpu 4 \
  --max-instances 10
```

### Azure Deployment

#### Container Instances
```bash
# Deploy to Azure Container Instances
az container create \
  --resource-group myResourceGroup \
  --name ecommerce-pipeline \
  --image your-registry/ecommerce-pipeline:latest \
  --cpu 4 \
  --memory 8 \
  --ports 8501 \
  --environment-variables CHUNK_SIZE=100000 LOG_LEVEL=INFO
```

#### Azure Kubernetes Service (AKS)
```bash
# Create AKS cluster
az aks create \
  --resource-group myResourceGroup \
  --name myAKSCluster \
  --node-count 3 \
  --node-vm-size Standard_D4s_v3 \
  --generate-ssh-keys

# Get credentials
az aks get-credentials --resource-group myResourceGroup --name myAKSCluster

# Deploy using kubectl
kubectl apply -f k8s/
```

## 🔧 Production Configuration

### Environment Variables
```bash
# Core configuration
export CHUNK_SIZE=100000
export LOG_LEVEL=INFO
export MEMORY_LIMIT_GB=8
export TEMP_DIR=/tmp
export DATA_DIR=/app/data

# Database configuration
export DUCKDB_MEMORY_LIMIT=4GB
export DUCKDB_THREADS=4

# Security
export SECRET_KEY=your-secret-key
export API_TOKEN=your-api-token

# Monitoring
export ENABLE_METRICS=true
export METRICS_PORT=9090
export LOG_FORMAT=json
```

### Production-Ready Configuration
```python
# config/production.py
import os

PRODUCTION_CONFIG = {
    'chunk_size': int(os.getenv('CHUNK_SIZE', 100000)),
    'log_level': os.getenv('LOG_LEVEL', 'INFO'),
    'memory_limit_gb': int(os.getenv('MEMORY_LIMIT_GB', 8)),
    'temp_dir': os.getenv('TEMP_DIR', '/tmp'),
    'data_dir': os.getenv('DATA_DIR', '/app/data'),

    # Performance settings
    'parallel_processing': True,
    'compression': 'snappy',
    'batch_size': 50000,

    # Security settings
    'secure_mode': True,
    'validate_inputs': True,
    'sanitize_file_paths': True,

    # Monitoring
    'enable_metrics': os.getenv('ENABLE_METRICS', 'false').lower() == 'true',
    'metrics_port': int(os.getenv('METRICS_PORT', 9090)),
    'health_check_port': int(os.getenv('HEALTH_CHECK_PORT', 8080)),
}
```

## 📊 Health Checks & Monitoring

### Health Check Endpoint
```python
# src/health.py
from fastapi import FastAPI
import psutil

app = FastAPI()

@app.get("/health")
def health_check():
    memory_percent = psutil.virtual_memory().percent
    disk_percent = psutil.disk_usage('/').percent

    status = "healthy"
    if memory_percent > 90 or disk_percent > 90:
        status = "degraded"
    if memory_percent > 95 or disk_percent > 95:
        status = "unhealthy"

    return {
        "status": status,
        "memory_percent": memory_percent,
        "disk_percent": disk_percent,
        "uptime": psutil.boot_time()
    }

@app.get("/ready")
def readiness_check():
    # Check if application is ready to serve requests
    try:
        # Test database connection
        import duckdb
        conn = duckdb.connect()
        conn.close()
        return {"status": "ready"}
    except Exception as e:
        return {"status": "not ready", "error": str(e)}, 503
```

### Prometheus Metrics
```python
# src/metrics.py
from prometheus_client import Counter, Histogram, Gauge, start_http_server

# Define metrics
PIPELINE_RUNS = Counter('pipeline_runs_total', 'Total pipeline runs')
PROCESSING_TIME = Histogram('pipeline_processing_seconds', 'Time spent processing')
MEMORY_USAGE = Gauge('pipeline_memory_usage_bytes', 'Current memory usage')
ROWS_PROCESSED = Counter('rows_processed_total', 'Total rows processed')

def start_metrics_server(port=9090):
    start_http_server(port)

def record_pipeline_run():
    PIPELINE_RUNS.inc()

def record_processing_time(duration):
    PROCESSING_TIME.observe(duration)
```

## 🔒 Security Configuration

### Secrets Management
```bash
# Using Kubernetes secrets
kubectl create secret generic pipeline-secrets \
  --from-literal=api-key=your-api-key \
  --from-literal=database-password=your-password

# Using AWS Secrets Manager
aws secretsmanager create-secret \
  --name pipeline/api-keys \
  --description "API keys for pipeline" \
  --secret-string '{"api_key":"your-api-key"}'
```

### Security Headers & HTTPS
```python
# src/security.py
import ssl
from typing import Dict

def get_ssl_context():
    context = ssl.create_default_context(ssl.Purpose.SERVER_AUTH)
    context.check_hostname = False
    context.verify_mode = ssl.CERT_NONE
    return context

def get_security_headers() -> Dict[str, str]:
    return {
        'X-Content-Type-Options': 'nosniff',
        'X-Frame-Options': 'DENY',
        'X-XSS-Protection': '1; mode=block',
        'Strict-Transport-Security': 'max-age=31536000; includeSubDomains',
        'Content-Security-Policy': "default-src 'self'"
    }
```

## 📈 Auto-scaling Configuration

### Kubernetes HPA
```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: pipeline-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: ecommerce-pipeline
  minReplicas: 2
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
  - type: Resource
    resource:
      name: memory
      target:
        type: Utilization
        averageUtilization: 80
```

### AWS Auto Scaling
```bash
# Create Auto Scaling Group
aws autoscaling create-auto-scaling-group \
  --auto-scaling-group-name pipeline-asg \
  --launch-template LaunchTemplateName=pipeline-template \
  --min-size 2 \
  --max-size 10 \
  --desired-capacity 2 \
  --target-group-arns arn:aws:elasticloadbalancing:region:account:targetgroup/pipeline-tg \
  --health-check-type ELB \
  --health-check-grace-period 300

# Create scaling policy
aws autoscaling put-scaling-policy \
  --auto-scaling-group-name pipeline-asg \
  --policy-name scale-up-policy \
  --policy-type TargetTrackingScaling \
  --target-tracking-configuration file://scaling-policy.json
```

## 🚀 Deployment Checklist

### Pre-deployment
- [ ] **Security scan** of Docker image
- [ ] **Load testing** with production data size
- [ ] **Resource limits** configured appropriately
- [ ] **Secrets** stored securely
- [ ] **Monitoring** and alerting configured
- [ ] **Backup strategy** implemented
- [ ] **Rollback plan** prepared

### Post-deployment
- [ ] **Health checks** passing
- [ ] **Metrics** being collected
- [ ] **Logs** being aggregated
- [ ] **Performance** within acceptable ranges
- [ ] **Auto-scaling** working correctly
- [ ] **Security** controls validated
- [ ] **Documentation** updated

This deployment guide provides comprehensive strategies for running the pipeline in production environments with proper monitoring, security, and scalability considerations.
