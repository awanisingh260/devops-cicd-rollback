#!/usr/bin/env bash
# Deploy an image, check its health, and roll back automatically if it is unhealthy.
# Usage: deploy.sh <image:tag> [simulate_failure true|false]
set -euo pipefail

NEW_IMAGE="${1:?Usage: deploy.sh <image:tag> [true|false]}"
SIMULATE_FAILURE="${2:-false}"
NAME="${CONTAINER_NAME:-tasktracker}"
PORT="${APP_PORT:-5000}"
RETRIES="${HEALTH_RETRIES:-10}"

log() { echo "[$(date '+%F %T')] $*"; }

start() {   # start <image> <simulate_failure>
    docker rm -f "$NAME" >/dev/null 2>&1 || true
    docker run -d --name "$NAME" --restart unless-stopped \
        -p "$PORT:5000" -e SIMULATE_FAILURE="$2" "$1" >/dev/null
}

healthy() {
    for i in $(seq 1 "$RETRIES"); do
        if docker exec "$NAME" python -c \
            "import urllib.request; urllib.request.urlopen('http://127.0.0.1:5000/health', timeout=2)" \
            >/dev/null 2>&1; then
            log "Health check passed (attempt $i)"
            return 0
        fi
        log "Health check attempt $i/$RETRIES failed"
        sleep 2
    done
    return 1
}

docker image inspect "$NEW_IMAGE" >/dev/null 2>&1 || { log "ERROR: image $NEW_IMAGE not found"; exit 2; }

# Remember what is running now, so that we can return to it.
PREVIOUS_IMAGE="$(docker inspect --format '{{.Config.Image}}' "$NAME" 2>/dev/null || true)"
log "Current image: ${PREVIOUS_IMAGE:-none}"
log "Deploying: $NEW_IMAGE"

if start "$NEW_IMAGE" "$SIMULATE_FAILURE" && healthy; then
    log "SUCCESS: $NEW_IMAGE is live on port $PORT"
    exit 0
fi

log "FAILED: $NEW_IMAGE is unhealthy"
docker logs --tail 20 "$NAME" 2>&1 || true

if [ -n "$PREVIOUS_IMAGE" ]; then
    log "ROLLBACK: restoring $PREVIOUS_IMAGE"
    if start "$PREVIOUS_IMAGE" false && healthy; then
        log "ROLLBACK COMPLETE: $PREVIOUS_IMAGE is live again"
    else
        log "CRITICAL: rollback also failed"
    fi
else
    log "No previous version to roll back to"
    docker rm -f "$NAME" >/dev/null 2>&1 || true
fi
exit 1
