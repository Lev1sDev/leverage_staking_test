FROM python:3.9.12

RUN apt-get update
RUN curl -sSL https://raw.githubusercontent.com/sdispater/poetry/master/get-poetry.py | python

WORKDIR /app
COPY poetry.lock pyproject.toml ./
ENV PATH="${PATH}:/root/.poetry/bin"
RUN poetry install

COPY . .
