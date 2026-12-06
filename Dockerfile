FROM python:3.11.10-slim
WORKDIR /app
COPY src ./src
COPY sample_calls.json ./sample_calls.json
CMD ["python", "-m", "src.cli", "sample_calls.json"]
