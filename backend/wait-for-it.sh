#!/usr/bin/env bash
#   Use this script to test if a given TCP host/port are available

set -e

HOST="$1"
shift

PORT="$1"
shift

TIMEOUT=60  # segundos máximos de espera
WAITED=0

while ! nc -z "$HOST" "$PORT"; do
  echo "Waiting for $HOST:$PORT..."
  sleep 1
  WAITED=$((WAITED+1))
  if [ "$WAITED" -ge "$TIMEOUT" ]; then
    echo "Timeout waiting for $HOST:$PORT"
    exit 1
  fi
done

exec "$@"