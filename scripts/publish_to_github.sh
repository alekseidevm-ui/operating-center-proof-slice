#!/usr/bin/env bash
set -euo pipefail

REPO_OWNER="alekseidevm-ui"
REPO_NAME="operating-center-proof-slice"
DESCRIPTION="Public-safe proof slice for an approval-gated autonomous operating-center agent."

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

python3 scripts/scan_public_safety.py
git status --short

if [ -n "$(git status --short)" ]; then
  echo "Working tree is not clean. Stop before publishing." >&2
  exit 1
fi

GH_BIN="${GH_BIN:-}"
if [ -z "$GH_BIN" ]; then
  GH_BIN="$(command -v gh 2>/dev/null || true)"
fi
if [ -z "$GH_BIN" ] && [ -x "/opt/homebrew/bin/gh" ]; then
  GH_BIN="/opt/homebrew/bin/gh"
fi

publish_with_git() {
  remote_url="git@github-alekseidevm-ui:${REPO_OWNER}/${REPO_NAME}.git"
  if git remote get-url origin >/dev/null 2>&1; then
    git remote set-url origin "$remote_url"
  else
    git remote add origin "$remote_url"
  fi
  git push "$remote_url" main:main
}

if [ -n "${GITHUB_TOKEN:-}" ]; then
  api_response="$(curl -fsS \
    -H "Authorization: Bearer ${GITHUB_TOKEN}" \
    -H "Accept: application/vnd.github+json" \
    https://api.github.com/user)"

  login="$(printf "%s" "$api_response" | python3 -c 'import json,sys; print(json.load(sys.stdin)["login"])')"
  if [ "$login" != "$REPO_OWNER" ]; then
    echo "Credential belongs to '$login', expected '$REPO_OWNER'. Stop." >&2
    exit 1
  fi

  repo_status="$(curl -sS -o /tmp/oc-proof-repo-check.json -w "%{http_code}" \
    -H "Authorization: Bearer ${GITHUB_TOKEN}" \
    -H "Accept: application/vnd.github+json" \
    "https://api.github.com/repos/${REPO_OWNER}/${REPO_NAME}")"

  if [ "$repo_status" = "404" ]; then
    curl -fsS \
      -X POST \
      -H "Authorization: Bearer ${GITHUB_TOKEN}" \
      -H "Accept: application/vnd.github+json" \
      https://api.github.com/user/repos \
      -d "{\"name\":\"${REPO_NAME}\",\"description\":\"${DESCRIPTION}\",\"private\":false,\"has_issues\":true,\"has_projects\":false,\"has_wiki\":false}" \
      >/tmp/oc-proof-create.json
  elif [ "$repo_status" != "200" ]; then
    cat /tmp/oc-proof-repo-check.json >&2
    exit 1
  fi

  remote_url="git@github-alekseidevm-ui:${REPO_OWNER}/${REPO_NAME}.git"
  if git remote get-url origin >/dev/null 2>&1; then
    git remote set-url origin "$remote_url"
  else
    git remote add origin "$remote_url"
  fi
  git -c "http.https://github.com/.extraHeader=Authorization: Bearer ${GITHUB_TOKEN}" \
    push "$remote_url" main:main
elif [ -n "$GH_BIN" ] && "$GH_BIN" auth status --hostname github.com >/dev/null 2>&1; then
  login="$("$GH_BIN" api user --jq .login)"
  if [ "$login" != "$REPO_OWNER" ]; then
    echo "GitHub CLI is authenticated as '$login', expected '$REPO_OWNER'. Stop." >&2
    exit 1
  fi
  if ! "$GH_BIN" repo view "${REPO_OWNER}/${REPO_NAME}" >/dev/null 2>&1; then
    "$GH_BIN" repo create "${REPO_OWNER}/${REPO_NAME}" \
      --public \
      --description "$DESCRIPTION" \
      --disable-wiki \
      --disable-projects
  fi
  "$GH_BIN" auth setup-git --hostname github.com
  publish_with_git
else
  echo "No non-interactive GitHub write credential is available." >&2
  echo "Use an already-authenticated GitHub CLI session for ${REPO_OWNER}, or set GITHUB_TOKEN only in the shell environment for this command." >&2
  exit 1
fi

echo "Published: https://github.com/${REPO_OWNER}/${REPO_NAME}"
