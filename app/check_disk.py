import os
import sys
import requests
import json
from datetime import datetime

# Environment variables
QB_URL = os.environ.get("QB_URL", "http://localhost:8080")
QB_USER = os.environ.get("QB_USER", "")
QB_PASS = os.environ.get("QB_PASS", "")
DOWNLOAD_PATH = os.environ.get("DOWNLOAD_PATH", "/")
FREE_SPACE_THRESHOLD_GB = int(os.environ.get("FREE_SPACE_THRESHOLD_GB", 10))
FREE_SPACE_MARGIN_GB = int(os.environ.get("FREE_SPACE_MARGIN_GB", 2))
RESUME_GB = FREE_SPACE_MARGIN_GB + FREE_SPACE_THRESHOLD_GB

# notifications
NOTIFICATION_SERVICE = os.environ.get("NOTIFICATION_SERVICE", "none")  # gotify, ntfy, pushover, none
NOTIFICATION_TITLE = os.environ.get("NOTIFICATION_TITLE", "Disk Monitor")

# Gotify
GOTIFY_URL = os.environ.get("GOTIFY_URL", "")
GOTIFY_TOKEN = os.environ.get("GOTIFY_TOKEN", "")
GOTIFY_PRIO = int(os.environ.get("GOTIFY_PRIO", 5))

# Ntfy
NTFY_URL = os.environ.get("NTFY_URL", "")
NTFY_TOPIC = os.environ.get("NTFY_TOPIC", "")

# Pushover
PUSHOVER_TOKEN = os.environ.get("PUSHOVER_TOKEN", "")
PUSHOVER_USER = os.environ.get("PUSHOVER_USER", "")

def send_notification(title: str, message: str):
    if NOTIFICATION_SERVICE.lower() == "gotify":
        if GOTIFY_URL and GOTIFY_TOKEN:
            try:
                requests.post(
                    f"{GOTIFY_URL}/message?token={GOTIFY_TOKEN}",
                    json={"title": title, "message": message, "priority": GOTIFY_PRIO},
                    timeout=5
                )
            except Exception as e:
                log(f"Failed to send Gotify notification: {e}")

    elif NOTIFICATION_SERVICE.lower() == "ntfy":
        if NTFY_URL and NTFY_TOPIC:
            try:
                requests.post(f"{NTFY_URL}/{NTFY_TOPIC}", data=message, timeout=5)
            except Exception as e:
                log(f"Failed to send Ntfy notification: {e}")

    elif NOTIFICATION_SERVICE.lower() == "pushover":
        if PUSHOVER_TOKEN and PUSHOVER_USER:
            try:
                requests.post(
                    "https://api.pushover.net/1/messages.json",
                    data={
                        "token": PUSHOVER_TOKEN,
                        "user": PUSHOVER_USER,
                        "message": message,
                        "title": title
                    },
                    timeout=5
                )
            except Exception as e:
                log(f"Failed to send Pushover notification: {e}")
    else:
        # No service configured
        pass

def get_download_state():
    """Return True if all downloads are paused/stopped, False if any are active."""
    session = requests.Session()
    # Login
    r = session.post(f"{QB_URL}/api/v2/auth/login", data={"username": QB_USER, "password": QB_PASS})
    if r.text != "Ok.":
        log("Failed to login to qBittorrent API")
        return None

    # Get torrent info
    r = session.get(f"{QB_URL}/api/v2/torrents/info")
    if r.status_code != 200:
        log(f"Failed to fetch torrent info: {r.status_code}")
        return None

    torrents = r.json()
    for t in torrents:
        if t["state"] in ["downloading", "stalledDL", "stalledUP"]:
            return False  # At least one active download
    return True  # All paused/stopped

def get_free_space_gb(path):
    st = os.statvfs(path)
    return st.f_bavail * st.f_frsize / (1024 ** 3)

def stop_all_downloads():
    session = requests.Session()
    # Login
    r = session.post(f"{QB_URL}/api/v2/auth/login", data={"username": QB_USER, "password": QB_PASS})
    log(f"Login response: {r.status_code} {r.text}")
    if r.text != "Ok.":
        return
    # Stop all torrents
    r = session.post(f"{QB_URL}/api/v2/torrents/stop", data={"hashes": "all"})
    if r.status_code == 200:
        log(f"Stop succeeded: {r.status_code} {r.text}")
        send_notification(NOTIFICATION_TITLE, f"❌✅ Downloads stopped: free space < {FREE_SPACE_THRESHOLD_GB} GB")
    else:
        log(f"Stop failed: {r.status_code} {r.text}")
        send_notification(NOTIFICATION_TITLE, f"❌❌ Stopping downloads failed: free space < {FREE_SPACE_THRESHOLD_GB} GB")

def start_all_downloads():
    session = requests.Session()
    # Login
    r = session.post(f"{QB_URL}/api/v2/auth/login", data={"username": QB_USER, "password": QB_PASS})
    log(f"Login response: {r.status_code} {r.text}")
    if r.text != "Ok.":
        return
    # Start all torrents
    r = session.post(f"{QB_URL}/api/v2/torrents/start", data={"hashes": "all"})
    if r.status_code == 200:
        log(f"Resuming succeeded: {r.status_code} {r.text}")
        send_notification(NOTIFICATION_TITLE, f"✅✅ Downloads resumed: free space > {RESUME_GB} GB")
    else:
        log(f"Resuming failed: {r.status_code} {r.text}")
        send_notification(NOTIFICATION_TITLE, f"✅❌ Resuming downloads failed: free space > {RESUME_GB} GB")

def log(msg):
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {msg}")

def main():
    if QB_USER == "" or QB_PASS == "":
        log("❌ QB_USER or QB_PASS is not set, exiting.")
        sys.exit(1)

    free_space = get_free_space_gb(DOWNLOAD_PATH)
    stopped = get_download_state()
    log(f"Free space: {free_space:.2f} GB")

    if free_space < FREE_SPACE_THRESHOLD_GB and not stopped:
        log("❌ Free space low")
        stop_all_downloads()
    elif free_space > (FREE_SPACE_THRESHOLD_GB + FREE_SPACE_MARGIN_GB) and stopped:
        log("✅ Disk space available")
        start_all_downloads()

if __name__ == "__main__":
    main()