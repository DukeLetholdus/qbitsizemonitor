#!/bin/bash
set -e

# Default interval in seconds
INTERVAL="${INTERVAL:-60}"

python3 /app/startup.py

# Function to handle termination
term_handler() {
    echo "Received SIGTERM, exiting..."
    exit 0
}

trap 'term_handler' SIGTERM

while true; do
    python3 /app/check_disk.py
    sleep "$INTERVAL"
done
