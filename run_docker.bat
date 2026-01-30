@echo off

REM Check if Docker is installed
where docker >nul 2>nul
if %errorlevel% neq 0 (
    echo Docker is not installed. Please install Docker from https://docs.docker.com/get-docker/ and restart the script.
    pause
    exit /b
) else (
    echo Docker is already installed.
)

REM Check if Python is installed
where python >nul 2>nul
if %errorlevel% neq 0 (
    echo Python is not installed. Please install Python from https://www.python.org/downloads/ and restart the script.
    pause
    exit /b
) else (
    echo Python is already installed.
)

REM Stop and remove the existing container (if it exists)
docker stop turnstile-container
docker rm turnstile-container

REM Build the Docker image
docker build -t turnstile-app .

REM Run the new container
docker run -d -p 5005:5000 -p 5901:5901 -e VNC_PASS=qwe123 --shm-size=2gb --restart always --name turnstile-container turnstile-app

REM Wait for the container to initialize (adjust as needed)
echo Waiting for Docker container to initialize...
timeout /t 10

REM Run the client.py script after the container is up
echo Running client.py script...
python client.py

REM End script
pause
