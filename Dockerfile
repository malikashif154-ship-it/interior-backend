# Use official Python 3.10 slim image
FROM python:3.10-slim

WORKDIR /app

# Copy requirements first for better caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the entire application
COPY . .

# Create non-root user (Hugging Face best practice)
RUN useradd -m -u 1000 user && chown -R user:user /app
USER user

# Hugging Face Spaces expects the app to listen on port 7860
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "7860"]