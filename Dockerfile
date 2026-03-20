FROM python:3.12-slim

WORKDIR /app

# prevent python from writing pyc files
ENV PYTHONDONTWRITEBYTECODE=1

# prevent python buffering logs
ENV PYTHONUNBUFFERED=1

RUN apt-get update && apt-get install -y \
    curl \
    bash-completion \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

RUN pip install --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]