# Use official Python 3.12 slim image for small footprint
FROM python:3.12-slim

# Set working directory
WORKDIR /app

# Install uv for ultra-fast deterministic dependency installation
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# Prevent Python from writing .pyc files and buffering stdout
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Copy dependency definitions AND local package files needed by editable install (-e .)
COPY pyproject.toml uv.lock requirements.txt README.md ./
COPY src/ ./src/

# Install dependencies system-wide inside the container
RUN uv pip install --system --no-cache -r requirements.txt

# Copy Streamlit configuration and entrypoint
COPY .streamlit/ ./.streamlit/
COPY app.py ./

# Expose Streamlit's default port
EXPOSE 8501

# Healthcheck using built-in Python urllib
HEALTHCHECK CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8501/_stcore/health')" || exit 1

# Run Streamlit in headless production mode
ENTRYPOINT ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]