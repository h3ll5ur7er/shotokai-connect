#!/bin/sh
# Starts the backend in a container: bring the database up to date, then serve.
set -eu

sks migrate

if [ "${SKS_SEED_DEMO:-false}" = "true" ]; then
  sks seed-demo /app/demo/demo-data.json
fi

if [ "${SKS_DEMO_SIGN_IN:-false}" = "true" ]; then
  echo "WARNING: demo sign-in is on. Anyone who reaches this service can act as any person." >&2
fi

# The language model may still be starting, or fetching itself on a first run. Let it
# read what it has not seen once it answers, without holding up the application.
sks embed-missing --wait 3600 &

exec uvicorn shotokai_connect.app:create_app --factory \
  --host 0.0.0.0 --port 8000 --proxy-headers --forwarded-allow-ips '*'
