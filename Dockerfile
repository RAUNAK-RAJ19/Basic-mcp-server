FROM python:3.12-slim
WORKDIR /app
COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install --no-cache-dir .
RUN mkdir -p /workspace
ENV NEXUS_WORKSPACE=/workspace
EXPOSE 8000
CMD ["python", "-m", "nexus_mcp", "--transport", "streamable-http"]
