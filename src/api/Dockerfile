####################################################################################################
# Building
####################################################################################################
FROM python:3.11 AS builder
RUN curl -sSL https://install.python-poetry.org | python3 - --version 1.3.1
WORKDIR /greenroad
COPY . .
ENV PATH="${PATH}:/root/.local/bin"
# Build core lib
WORKDIR /greenroad/core
RUN poetry build --format wheel
# Build API
WORKDIR /greenroad/api
RUN poetry build --format wheel

####################################################################################################
# Deployment
####################################################################################################
FROM python:3.11
RUN useradd --create-home --shell /bin/bash user && mkdir /home/user/greenroad
WORKDIR /home/user/greenroad

RUN python -m pip install --upgrade pip
COPY --from=builder /greenroad/core/dist ./dist
COPY --from=builder /greenroad/api/dist ./dist
RUN pip install --find-links=dist/ greenroad-api

USER user
ENV GREENROAD_CONF=/home/user/greenroad/conf.json
CMD python -m uvicorn greenroad.api.main:app --host 0.0.0.0 --log-config /home/user/greenroad/log.ini