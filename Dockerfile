# Dockerfile

# Use a slim Python image
FROM python:3.10-slim

# Set environment variable for unbuffered output
ENV PYTHONUNBUFFERED 1

# Install system dependencies needed for OpenCV (headless version)
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    libgl1 \
    libsm6 \
    libxrender1 \
    && rm -rf /var/lib/apt/lists/*

# Set the working directory
WORKDIR /app

# Copy the requirements file and install Python dependencies
COPY requirements.txt /app/
# Use --no-cache-dir for smaller image size
RUN pip install --no-cache-dir -r requirements.txt

# Create directories for models and uploads
RUN mkdir -p /app/models /app/static/uploads /app/utils

# Copy the rest of the application code
COPY . /app

# Expose the port where Gunicorn will run
EXPOSE 8000

# Command to run the application using Gunicorn (4 workers)
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:8000", "app:app"]