# Use Python base image
FROM python:3.11-slim

# Set working directory inside container
WORKDIR /app

# Copy requirements file
COPY requirements.txt .

# Install Python dependencies
RUN pip install flask flask-cors

# Copy all backend files
COPY . .

# Tell Docker which port to expose
EXPOSE 5000

# Command to run the app
CMD ["python", "app.py"]