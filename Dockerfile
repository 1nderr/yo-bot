FROM python:3.12
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /app

ENV UV_NO_DEV=1

COPY pyproject.toml uv.lock .python-version ./

RUN uv sync --locked --no-install-project

COPY . /app

RUN uv sync --locked

CMD [ "uv", "run", "start" ]
