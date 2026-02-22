FROM python:3.11-slim
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN pip install -U uv && uv sync
COPY app ./app
COPY docs ./docs
EXPOSE 8000
CMD ["uv","run","uvicorn","app.main:app","--host","0.0.0.0","--port","8000"]
