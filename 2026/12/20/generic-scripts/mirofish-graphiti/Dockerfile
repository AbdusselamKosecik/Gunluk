FROM python:3.12-slim
WORKDIR /app
RUN pip install --no-cache-dir "graphiti-core[falkordb]==1.0.1" "fastapi>=0.115,<1" "uvicorn>=0.30,<1"
COPY kopru.py .
EXPOSE 8100
CMD ["uvicorn", "kopru:app", "--host", "0.0.0.0", "--port", "8100", "--no-access-log"]
