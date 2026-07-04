#!/bin/sh
set -eu

if [ ! -f "${CONFIG_PATH:-config.yaml}" ]; then
  cp config.example.yaml "${CONFIG_PATH:-config.yaml}"
fi

exec "$@"
