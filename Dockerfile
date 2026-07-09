# Use official lightweight Python 3.11 image
FROM python:3.11-slim

# Prevent Python from writing .pyc files and enable unbuffered logging
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Set the working directory
WORKDIR /app

# Install system dependencies (needed for compiling some packages if required)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements files
COPY backend/requirements.txt ./backend_requirements.txt
COPY frontend/requirements.txt ./frontend_requirements.txt

# Install backend and frontend python packages
RUN pip install --no-cache-dir -r ./backend_requirements.txt
RUN pip install --no-cache-dir -r ./frontend_requirements.txt

# Copy project source code
COPY . .

# Make start script executable
RUN chmod +x /app/start.sh

# Expose FastAPI (8000) and Streamlit (8501) ports
EXPOSE 8000
EXPOSE 8501

# Run the startup script to launch both services
ENTRYPOINT ["/app/start.sh"]
