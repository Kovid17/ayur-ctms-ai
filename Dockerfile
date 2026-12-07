# Use official lightweight Python image
FROM python:3.12-slim

# Set working directory inside the container
WORKDIR /app

# Copy and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the project files
COPY . .

# Expose Streamlit's default port
EXPOSE 8501

# Healthcheck for cloud platforms (Google Cloud Run / AWS ECS)
HEALTHCHECK CMD curl --fail http://localhost:8501/_stcore/health || exit 1

# Launch the dashboard
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]