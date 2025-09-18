# Base image with Python
FROM python:3.12-slim

# Set working directory
WORKDIR /app

# Copy the Python script
COPY check_disk.py /app/check_disk.py
COPY startup.py /app/startup.py

# Copy the entrypoint script
COPY entrypoint.sh /app/entrypoint.sh

# Make entrypoint executable
RUN chmod +x /app/entrypoint.sh

# Install any Python dependencies (if needed)
RUN pip install --no-cache-dir requests

# Set entrypoint
ENTRYPOINT ["/app/entrypoint.sh"]
