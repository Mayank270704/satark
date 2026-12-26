# Build from the project folder: docker build -f backend/Dockerfile .
FROM python:3.13-slim

WORKDIR /app
COPY backend/pyproject.toml backend/
COPY backend/satark backend/satark
RUN pip install --no-cache-dir "./backend[gemini]"
COPY data/messages.csv data/advice.yaml data/
COPY models models
COPY reports reports

RUN useradd --create-home satark && chown satark /app
USER satark
ENV SATARK_ROOT=/app
EXPOSE 8000
CMD ["uvicorn", "satark.api:app", "--host", "0.0.0.0", "--port", "8000"]
