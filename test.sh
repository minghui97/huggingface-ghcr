#!/bin/bash
set -eu
export STUDY_KEY=$(python3 -c 'import secrets; print(secrets.token_hex(24))')
docker run -d --rm --network host --name test743b --read-only --tmpfs /tmp -e STUDY_KEY "$1" --host 127.0.0.1 --port 58846 main:app
trap 'docker logs test743b 2>&1 | tail -16; docker stop test743b || true' EXIT
for ((i=0;i<90;i++)); do
  if curl -fs http://127.0.0.1:58846/version/gpt2; then break; fi
  docker inspect -f '{{.State.Running}}' test743b >/dev/null || exit 1
  sleep 1
done
python3 -u "$(dirname "$0")/probe.py"
