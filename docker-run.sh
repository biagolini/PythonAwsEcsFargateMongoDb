#!/bin/bash

CONTAINER_NAME="mongodb-flask-app"
IMAGE_NAME="mongodb-flask-app"

# Stop and remove existing container if running
echo "Stopping existing container..."
docker stop $CONTAINER_NAME 2>/dev/null || true
docker rm $CONTAINER_NAME 2>/dev/null || true

# Build the Docker image
echo "Building new image..."
docker build -t $IMAGE_NAME .

# Run the new container
echo "Starting new container..."
docker run -d -p 5001:5000 \
  --name $CONTAINER_NAME \
  --env-file .env.local \
  $IMAGE_NAME

echo "Container started successfully!"
echo "Test with: curl 'http://localhost:5001/movies?genre=Short'"