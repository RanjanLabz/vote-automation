# Voting system bypass

This application is a voting system bypass that solves the Cloudflare Turnstile CAPTCHA for you. The app utilizes a local solver API that integrates Docker and Python to retrieve Turnstile tokens and automate the voting process.

The user-friendly interface allows you to simply input values such as the sitekey, URL, profile ID, and vote type, then automatically solve the CAPTCHA and cast votes on your behalf. It fetches the necessary data, processes the CAPTCHA, and votes, all with minimal user interaction.

---

## ⚙️ Requirements

- **Docker**: Install Docker on your machine. Follow the instructions from [Docker's official website](https://docs.docker.com/get-docker/).
- **Python**: Python 3.x is required. Install it from [Python's official website](https://www.python.org/downloads/).

---

## 🛠️ Installation & Setup

1. Clone or download the repository.
2. Make sure you have Docker and Python installed on your machine.

---

## 🖥️ Running the Application

### For Windows (Using `start.bat`)

1. Double-click `start.bat` to run the application.
   - The script will:
     - Check if Docker and Python are installed.
     - Stop and remove any existing Docker containers.
     - Build the Docker image (`turnstile-app`).
     - Run the Docker container.
     - Run the Python script (`client.py`).

### For Linux/macOS (Using `start.sh`)

1. Open the terminal and navigate to the folder where `start.sh` is located.
2. Give the script execute permissions:
   ```bash
   chmod +x start.sh
