# Start from a small official Python image
FROM python:3.13-slim

# Print logs immediately
ENV PYTHONUNBUFFERED=1

# All following commands run inside /app
WORKDIR /app

# Install dependencies first, so Docker can reuse this step when only code changes
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the project code
COPY . .

EXPOSE 8000

# 0.0.0.0 lets your computer reach the server inside the container
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
