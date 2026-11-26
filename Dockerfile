# syntax=docker/dockerfile:1.4
FROM --platform=$BUILDPLATFORM python:3.10-alpine AS builder

RUN apk add --no-cache tzdata
ENV TZ=Europe/Prague

WORKDIR /simuchat

COPY requirements.txt .
RUN --mount=type=cache,target=/root/.cache/pip \
    pip3 install -r requirements.txt

COPY . .

ENTRYPOINT ["python3"]
# CMD ["main.py"]
CMD ["-m","gunicorn","--worker-class", "eventlet", "-w", "1", "--access-logfile", "-", "-b", "0.0.0.0:8000", "application:create_app()", "--reload"]

FROM builder as dev-envs

RUN <<EOF
apk update
apk add git
EOF

RUN <<EOF
addgroup -S docker
adduser -S --shell /bin/bash --ingroup docker vscode
EOF
# install Docker tools (cli, buildx, compose)
COPY --from=gloursdocker/docker / /
