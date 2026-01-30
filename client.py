from flask import Flask, render_template, request, jsonify
import requests
import time
import json
import webbrowser
import threading

app = Flask(__name__)

# Hardcoded default values
SITEKEY = "0x4AAAAAACU0HhFzKmX2XbPy"
PAGE_URL = "https://rate.ekantipur.com"
ACTION = "politician_vote"
PROFILE_ID = "6159c35f-b2f3-4cc4-b596-15546af2cc8c"
VOTE_TYPE = "approve"
PROXY = None  # Initially set to None

# Store logs for frontend display
logs = []

# Function to append logs
def log_message(message):
    logs.append(message)

# Fetch profiles list from the API (with no page limit)
def get_profiles():
    """Fetch all profiles from the API, loop through all pages."""
    BASE = "https://rate-api.ekantipur.com"
    limit = 20  # Profiles per page
    page = 0
    profiles = []

    while True:
        url = f"{BASE}/api/profiles?limit={limit}&page={page}"

        try:
            response = requests.get(url, headers={"accept": "application/json, text/plain, */*"})
            response.raise_for_status()
            data = response.json()

            if not data['data']:
                break  # Stop if no more profiles are returned

            profiles.extend(data['data'])  # Add the fetched profiles to the list
            page += 1  # Move to the next page

        except requests.RequestException as e:
            log_message(f"Error fetching profiles: {e}")
            break

    return profiles

# Function to get the Turnstile token from the solver API
def get_turnstile_token(sitekey, url, action="politician_vote", solver_base="http://127.0.0.1:5005", proxy=None):
    """Request a Turnstile token from the local solver API."""
    params = {
        "sitekey": sitekey,
        "url": url.strip().rstrip('/'),  # Clean trailing slash
    }
    if proxy:
        params["proxy"] = proxy  # Include proxy only if provided
    if action:
        params["action"] = action.strip()

    log_message(f"→ Starting solve for sitekey: {sitekey[:10]}... at URL: {url}")

    try:
        r = requests.get(f"{solver_base}/turnstile", params=params, timeout=30)
        r.raise_for_status()
        data = r.json()
        task_id = data.get("task_id")
        if not task_id:
            raise ValueError("No task_id in response")
        log_message(f"  Task created → ID: {task_id}")
    except Exception as e:
        raise RuntimeError(f"Failed to create solve task: {str(e)}")

    start = time.time()
    retries = 0
    max_retries = 10  # Stop after 10 retries

    while time.time() - start < 180 and retries < max_retries:
        try:
            r = requests.get(f"{solver_base}/result?id={task_id}", timeout=15)
            r.raise_for_status()
            result = r.json()

            if result.get("status") == "success" and result.get("token"):
                log_message(f"  ✓ Token solved in {result.get('elapsed_time', '?')} seconds")
                return result["token"]

            retries += 1
            time.sleep(5)

        except requests.RequestException:
            time.sleep(4)

    if retries >= max_retries:
        raise TimeoutError("Solver timeout: no token after 10 retries")

    raise TimeoutError("Solver timeout: no token after 180 seconds")

# Function to send the vote using the obtained token
def send_vote(token, profile_id, vote_type="approve"):
    """Send vote to production API."""
    api_url = "https://rate-api.ekantipur.com/api/votes"
    
    payload = {
        "captchaToken": token,
        "profileId": profile_id,
        "vote": vote_type
    }

    headers = {
        "Content-Type": "application/json",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }

    try:
        response = requests.post(api_url, json=payload, headers=headers, timeout=20)
        response.raise_for_status()
        log_message("VOTE SUCCESS!")
        log_message(f"Status: {response.status_code}")
        return "Vote Success!"

    except requests.exceptions.HTTPError as http_err:
        log_message(f"HTTP Error: {http_err}")
        return f"HTTP Error: {http_err}"

    except Exception as e:
        log_message(f"Vote failed: {str(e)}")
        return f"Vote failed: {str(e)}"

@app.route('/')
def index():
    """Render the HTML page."""
    profiles = get_profiles()
    return render_template('index.html', profiles=profiles, logs=logs, sitekey=SITEKEY, page_url=PAGE_URL)

@app.route('/submit', methods=['POST'])
def submit():
    """Handle the form submission."""
    sitekey = request.form['sitekey']
    url = request.form['url']
    profile_id = request.form['profile_id']
    vote_type = request.form['vote_type']
    proxy = request.form['proxy']
    num_votes = int(request.form['num_votes'])

    try:
        for i in range(num_votes):  # Run the voting process multiple times based on user input
            log_message(f"Running vote {i + 1}/{num_votes}...")

            # Fetch the Turnstile token
            token = get_turnstile_token(sitekey, url, solver_base="http://127.0.0.1:5005", proxy=proxy)

            log_message(f"Token obtained successfully: {token[:120]}..." if len(token) > 120 else token)

            # Send the vote using the obtained token
            send_vote(token, profile_id, vote_type)

        return jsonify({"status": "success", "message": f"{num_votes} votes sent successfully!"})
    
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)})

# Function to open the browser automatically after Flask app starts
def open_browser():
    import webbrowser
    webbrowser.open("http://127.0.0.1:5000")

if __name__ == "__main__":
    # Run the browser opener in a separate thread to open it immediately after the Flask app starts
    threading.Thread(target=open_browser).start()
    app.run(debug=True)
