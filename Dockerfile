FROM python:3.9.12

RUN apt-get update
RUN curl -sSL https://install.python-poetry.org | python -
ENV PATH="/root/.local/bin:$PATH"

WORKDIR /app
COPY poetry.lock pyproject.toml ./
RUN poetry install

COPY . .
