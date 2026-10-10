FROM python:3.14.4-slim

ENV PYTHONUNBUFFERED=1 \
    UV_LINK_MODE=copy \
    HF_HOME=/hf_cache

WORKDIR  /app


RUN pip install --no-cache-dir uv


COPY pyproject.toml uv.lock ./

RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-install-project

COPY /src ./src

COPY Makefile README.md ./

CMD ["bash"]
