#!/bin/bash

# Check if Docker is installed
if ! command -v docker &> /dev/null
then
    echo "Docker is not installed. Installing Docker..."
    # Install Docker (for Linux and MacOS)
    if [ "$(uname)" == "Darwin" ]; then
        # MacOS - Homebrew installation
        brew install --cask docker
        open -a Docker
        echo "Docker installed. Please start Docker manually if needed."
    else
        # Linux (Debian-based)
        sudo apt update
        sudo apt install -y docker.io
        sudo systemctl enable --now docker
        echo "Docker installed."
    fi
else
    echo "Docker is already installed."
fi

# Check if Python is installed
if ! command -v python3 &> /dev/null
then
    echo "Python is not installed. Installing Python..."
    # Install Python (for Linux and MacOS)
    if [ "$(uname)" == "Darwin" ]; then
        # MacOS - Homebrew installation
        brew install python
        echo "Python installed."
    else
        # Linux (Debian-based)
        sudo apt update
        sudo apt install -y python3 python3-pip
        echo "Python installed."
    fi
else
    echo "Python is already installed."
fi

# Stop and remove the existing Docker container
docker stop turnstile-container
docker rm turnstile-container

# Build the Docker image
docker build -t turnstile-app .

# Run the new container
docker run -t -p 5005:5000 -p 5901:5901 -e VNC_PASS=qwe123 --shm-size=2gb --restart always --name turnstile-container turnstile-app

# Run the client.py script after the container is up
echo "Running client.py script..."
python3 client.py
