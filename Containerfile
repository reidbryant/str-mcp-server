FROM python:3.12-slim

WORKDIR /app

COPY pyproject.toml .
COPY str_mcp_server/ ./str_mcp_server/

RUN pip install --no-cache-dir .

EXPOSE 5001

CMD ["str-mcp-server"]
