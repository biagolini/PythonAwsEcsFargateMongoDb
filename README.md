# Python AWS ECS Fargate MongoDB

A Flask API that connects to MongoDB Atlas and provides movie search functionality by genre. Designed to run on AWS ECS Fargate with secure credential management.

## Overview

This application provides a REST API to search movies by genre from a MongoDB Atlas database. It returns up to 10 movies matching the specified genre.

**Database:** Uses MongoDB's sample_mflix database, which contains movie data from the MongoDB Atlas sample datasets. See `documentation/sample_doc.json` for an example document structure. More information about this database can be found in the [MongoDB documentation](https://www.mongodb.com/docs/atlas/sample-data/sample-mflix/).

**API Endpoints:**
- `GET /movies?genre={genre}` - Search movies by genre
- `GET /health` - Health check endpoint

## Local Development

### Prerequisites
- Python 3.11+
- Docker
- MongoDB Atlas connection

### Setup

1. **Clone and navigate to the project:**
```bash
git clone git@github.com:biagolini/PythonAwsEcsFargateMongoDb.git
cd PythonAwsEcsFargateMongoDb
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

3. **Configure environment variables:**
```bash
# Copy and edit the local environment file
cp .env.example .env.local
# Edit .env.local with your MongoDB credentials
```

4. **Run locally (Python):**
```bash
export MONGO_USERNAME=your_username
export MONGO_PASSWORD=your_password
export MONGO_HOST=your_cluster.mongodb.net
export MONGO_DATABASE=sample_mflix
export MONGO_APP_NAME=poc-app
python app.py
```

5. **Test the API:**
```bash
curl 'http://localhost:5000/movies?genre=Short'
```

## Docker Local Testing

### Build and Run
```bash
# Make script executable (first time only)
chmod +x docker-run.sh

# Build and run container
./docker-run.sh
```

### Manual Docker Commands
```bash
# Build image
docker build -t mongodb-flask-app .

# Run container with name for easy management
docker run -d -p 5001:5000 --name mongodb-flask-app --env-file .env.local mongodb-flask-app

# Stop and remove container
docker stop mongodb-flask-app && docker rm mongodb-flask-app
```

### Test Docker Container
```bash
curl 'http://localhost:5001/movies?genre=Short'
curl 'http://localhost:5001/health'
```

## AWS ECS Fargate Deployment

### AWS Secrets Manager Setup

Create secrets for MongoDB credentials:

```bash
# Create secret for MongoDB credentials
aws secretsmanager create-secret \
  --name "mongodb-credentials" \
  --description "MongoDB Atlas credentials" \
  --secret-string '{
    "username": "your_mongodb_username",
    "password": "your_mongodb_password"
  }'
```

### AWS Systems Manager Parameter Store Setup

Create parameters for non-sensitive configuration:

```bash
# MongoDB host
aws ssm put-parameter \
  --name "/mongodb/host" \
  --value "your_cluster.mongodb.net" \
  --type "String"

# Database name
aws ssm put-parameter \
  --name "/mongodb/database" \
  --value "sample_mflix" \
  --type "String"

# Application name
aws ssm put-parameter \
  --name "/mongodb/app-name" \
  --value "poc-app" \
  --type "String"
```

### ECS Task Definition

```json
{
  "family": "mongodb-flask-app",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "256",
  "memory": "512",
  "executionRoleArn": "arn:aws:iam::ACCOUNT:role/ecsTaskExecutionRole",
  "taskRoleArn": "arn:aws:iam::ACCOUNT:role/ecsTaskRole",
  "containerDefinitions": [
    {
      "name": "mongodb-flask-app",
      "image": "ACCOUNT.dkr.ecr.REGION.amazonaws.com/mongodb-flask-app:latest",
      "portMappings": [
        {
          "containerPort": 5000,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {
          "name": "MONGO_HOST",
          "value": "your_cluster.mongodb.net"
        },
        {
          "name": "MONGO_DATABASE",
          "value": "sample_mflix"
        },
        {
          "name": "MONGO_APP_NAME",
          "value": "poc-app"
        }
      ],
      "secrets": [
        {
          "name": "MONGO_USERNAME",
          "valueFrom": "arn:aws:secretsmanager:REGION:ACCOUNT:secret:mongodb-credentials:username::"
        },
        {
          "name": "MONGO_PASSWORD",
          "valueFrom": "arn:aws:secretsmanager:REGION:ACCOUNT:secret:mongodb-credentials:password::"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/mongodb-flask-app",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "ecs"
        }
      },
      "healthCheck": {
        "command": ["CMD-SHELL", "curl -f http://localhost:5000/health || exit 1"],
        "interval": 30,
        "timeout": 5,
        "retries": 3,
        "startPeriod": 60
      }
    }
  ]
}
```

### Required IAM Permissions

**Task Execution Role** needs:
- `secretsmanager:GetSecretValue` for MongoDB credentials
- `ssm:GetParameters` for Parameter Store values
- ECR and CloudWatch Logs permissions

**Task Role** needs:
- Any additional permissions your application requires

### ECS Service Configuration

```json
{
  "serviceName": "mongodb-flask-service",
  "cluster": "your-cluster",
  "taskDefinition": "mongodb-flask-app",
  "desiredCount": 2,
  "launchType": "FARGATE",
  "networkConfiguration": {
    "awsvpcConfiguration": {
      "subnets": ["subnet-xxx", "subnet-yyy"],
      "securityGroups": ["sg-xxx"],
      "assignPublicIp": "ENABLED"
    }
  },
  "loadBalancers": [
    {
      "targetGroupArn": "arn:aws:elasticloadbalancing:...",
      "containerName": "mongodb-flask-app",
      "containerPort": 5000
    }
  ]
}
```

## Environment Variables

| Variable | Description | Source |
|----------|-------------|---------|
| `MONGO_USERNAME` | MongoDB username | Secrets Manager |
| `MONGO_PASSWORD` | MongoDB password | Secrets Manager |
| `MONGO_HOST` | MongoDB cluster host | Parameter Store |
| `MONGO_DATABASE` | Database name | Parameter Store |
| `MONGO_APP_NAME` | Application name | Parameter Store |

## Security Best Practices

- Credentials stored in AWS Secrets Manager
- Non-sensitive config in Parameter Store
- No hardcoded credentials in code or Docker image
- Health check endpoint for monitoring
- Proper IAM role separation

## Example API Response

```json
{
  "genre": "Short",
  "count": 10,
  "movies": [
    {
      "title": "The Great Train Robbery",
      "year": 1903,
      "genres": ["Short", "Western"],
      "runtime": 11
    }
  ]
}
```