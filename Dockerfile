FROM python:3.9.12

WORKDIR /app
COPY poetry.lock pyproject.toml ./
RUN apt-get update && curl -sSL https://raw.githubusercontent.com/sdispater/poetry/master/get-poetry.py | python \
                   && poetry install

COPY . .
RUN ["pytest", "-v"]
