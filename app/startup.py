from datetime import datetime
import os

def log(msg):
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {msg}")

QB_URL = os.environ.get("QB_URL", "http://localhost:8080")
QB_USER = os.environ.get("QB_USER", "")
QB_PASS = os.environ.get("QB_PASS", "")
DOWNLOAD_PATH = os.environ.get("DOWNLOAD_PATH", "/")
INTERVAL = int(os.environ.get("INTERVAL", 60))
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

log(f"qBittorrent path: {QB_URL}")
log(f"Free space threshold: {FREE_SPACE_THRESHOLD_GB} GB")
log(f"Resuming at: {RESUME_GB} GB Free")
if NOTIFICATION_SERVICE.lower == "gotify":
    if GOTIFY_URL == "" or GOTIFY_TOKEN == "":
        log("Provide gotify credentials (GOTIFY_URL, GOTIFY_TOKEN)")
    else:
        log(f"Sending notifications to Gotify")
elif NOTIFICATION_SERVICE.lower == "ntfy":
    if NTFY_URL == "" or NTFY_TOPIC == "":
        log("Provide gotify credentials (NTFY_URL, NTFY_TOPIC)")
    else:
        log(f"Sending notifications to Ntfy")   
elif NOTIFICATION_SERVICE.lower == "pushover":
    if PUSHOVER_TOKEN == "" or PUSHOVER_USER == "":
        log("Provide gotify credentials (PUSHOVER_TOKEN, PUSHOVER_USER)")
    else:
        log(f"Sending notifications to Pushover")    
elif NOTIFICATION_SERVICE.lower == "":
    log("Not sending notifications. No provided service")
else:
    log("Not sending notifications. No valid provided service")
log(f"Started succesfully. Running disk monitor every {INTERVAL} seconds...")