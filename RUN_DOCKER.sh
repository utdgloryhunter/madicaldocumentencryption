#!/bin/bash

# Simple script to run Hospital ABE System with Docker

echo "🏥 Building Hospital Communication System with Docker..."
echo ""

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed"
    echo "Please install Docker from https://www.docker.com/"
    exit 1
fi

# Check if docker-compose is available
if command -v docker-compose &> /dev/null; then
    echo "✓ Using docker-compose"
    echo ""
    echo "Building and starting containers..."
    docker-compose up --build
elif command -v docker &> /dev/null && docker compose version &> /dev/null; then
    echo "✓ Using docker compose (new version)"
    echo ""
    echo "Building and starting containers..."
    docker compose up --build
else
    echo "⚠️  docker-compose not found, using plain Docker"
    echo ""
    echo "Building image..."
    docker build -t hospital-abe .
    
    echo ""
    echo "Running container..."
    docker run -it --rm hospital-abe
fi



