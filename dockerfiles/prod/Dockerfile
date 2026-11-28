FROM docker.arvancloud.ir/python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /usr/src/core

COPY requirements.txt .
RUN pip install -i https://mirror-pypi.runflare.com/simple --upgrade pip \
 && pip install -i https://mirror-pypi.runflare.com/simple -r requirements.txt

COPY ./core .

EXPOSE 8000
CMD ["fastapi", "run", "main.py", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]