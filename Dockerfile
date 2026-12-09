FROM python:3.12-slim
WORKDIR /srv

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app/ app/
COPY tests/ tests/

ARG APP_VERSION=dev
ENV APP_VERSION=$APP_VERSION

USER nobody
EXPOSE 5000
# One worker, because tasks are kept in memory.
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "1", "app.app:app"]
