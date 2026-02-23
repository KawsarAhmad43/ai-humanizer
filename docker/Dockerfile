# Use an official Python runtime as a parent image
FROM python:3.12-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DEBIAN_FRONTEND=noninteractive

# Set work directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# Install python dependencies from requirements.txt
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Verify transformers installation
COPY check_transformers.py .
RUN python check_transformers.py && rm check_transformers.py

# Copy the entire project
COPY . .

# Expose port (FastAPI default for this app)
EXPOSE 7000

# Command to run the application
# Assumes app/main.py exists and has an 'app' object
# We use 'app.main:app' assuming 'app' package
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "7000"]
