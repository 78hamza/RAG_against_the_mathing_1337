FROM python:3.14.4-slim

WORKDIR /app

RUN pip install --no-cache-dir uv

COPY pyproject.toml uv.lock /.

RUN uv sync --locked --no-install-project 

COPY . .

ENTRYPOINT ["uv", "run", "python", "-m", "src"]

CMD ["--help"]

