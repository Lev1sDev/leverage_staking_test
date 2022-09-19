FROM python:3.9.12

RUN apt-get update
RUN curl -sSL https://install.python-poetry.org | python -
ENV PATH="${PATH}:/root/.poetry/bin"

WORKDIR /app
COPY poetry.lock pyproject.toml ./
RUN poetry install

COPY . .
