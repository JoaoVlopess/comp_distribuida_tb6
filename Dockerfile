FROM python:3.11.13-slim-bookworm AS api
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
WORKDIR /srv/music
COPY requirements.txt requirements-lock.txt .
RUN pip install --no-cache-dir -c requirements-lock.txt -r requirements.txt
COPY app app
COPY protos protos
COPY scripts scripts
COPY main.py .

FROM api AS tools
COPY requirements-tools.txt .
RUN pip install --no-cache-dir -c requirements-lock.txt -r requirements-tools.txt
COPY tests tests
COPY benchmark benchmark
COPY pytest.ini .
