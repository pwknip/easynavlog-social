#!/usr/bin/env bash
# Renew the 60-day Instagram token and store it back in the repo secret.
set -euo pipefail
new=$(curl -fsS "https://graph.instagram.com/refresh_access_token?grant_type=ig_refresh_token&access_token=${IG_TOKEN}" \
  | python3 -c 'import json,sys; print(json.load(sys.stdin)["access_token"])')
echo "::add-mask::$new"
printf '%s' "$new" | gh secret set IG_TOKEN --repo "$GITHUB_REPOSITORY"
