# Use official lightweight Python image
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Copy requirements and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Run the app on port 8080 (Cloud Run's default)
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080"]
