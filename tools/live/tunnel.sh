#!/bin/bash
# Expose http://localhost:3000 publicly and print the https URL. Tries several free tunnels in turn:
# Cloudflare quick tunnels often refuse GitHub's addresses (HTTP 429), so SSH-based ones follow.
set -u
LOG=${1:-tunnel.log}
SSH_OPTS="-o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o ServerAliveInterval=30 -o ExitOnForwardFailure=yes"

wait_for() {  # wait_for <regex> <seconds>
  for _ in $(seq 1 "$2"); do
    URL=$(grep -oE "$1" "$LOG" | head -1)
    [ -n "$URL" ] && { echo "$URL"; return 0; }
    sleep 1
  done
  return 1
}

for attempt in 1 2; do
  : > "$LOG"
  echo "cloudflare attempt $attempt" >&2
  nohup cloudflared tunnel --no-autoupdate --url http://localhost:3000 >> "$LOG" 2>&1 &
  if wait_for 'https://[a-z0-9-]+\.trycloudflare\.com' 40; then exit 0; fi
  pkill -f cloudflared; sleep 5
done

: > "$LOG"
nohup ssh $SSH_OPTS -R 80:localhost:3000 nokey@localhost.run >> "$LOG" 2>&1 &
if wait_for 'https://[a-z0-9-]+\.lhr\.life' 40; then exit 0; fi
echo "localhost.run failed:" >&2; tail -5 "$LOG" >&2
pkill -f "nokey@localhost.run"; sleep 2

: > "$LOG"
nohup ssh $SSH_OPTS -p 443 -R0:localhost:3000 a.pinggy.io >> "$LOG" 2>&1 &
if wait_for 'https://[a-z0-9-]+\.(run\.pinggy-free\.link|free\.pinggy\.net|a\.free\.pinggy\.link)' 40; then exit 0; fi

echo "no tunnel came up" >&2
cat "$LOG" >&2
exit 1
