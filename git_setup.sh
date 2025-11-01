#!/usr/bin/env bash
set -euo pipefail

# Safe git setup & push script.
# Usage:
#   ./git_setup.sh            # add remote if missing, create commit if needed, then push (will prompt for credentials if required)
#   ./git_setup.sh --force    # overwrite existing origin and push
#
# If you set GITHUB_TOKEN in your environment, the script will use it for HTTPS push:
#   export GITHUB_TOKEN="ghp_..."   # keep token secret
# Then run:
#   ./git_setup.sh

REMOTE_BASE="https://github.com/vamsi-lpu18/alemeno_project.git"
FORCE=0

for arg in "$@"; do
  case "$arg" in
    --force|-f) FORCE=1 ;;
    *) ;;
  esac
done

echo "Running git setup in $(pwd)"

# initialize git if not already a repo
if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  echo "Git repository detected."
else
  echo "No git repository found — initializing..."
  git init
fi

# decide remote URL - if GITHUB_TOKEN provided use token-auth URL for push
if [ -n "${GITHUB_TOKEN:-}" ]; then
  # Do not print token
  AUTH_REMOTE_URL="https://${GITHUB_TOKEN}@github.com/vamsi-lpu18/alemeno_project.git"
  echo "GITHUB_TOKEN detected — using token for remote push (token not echoed)."
else
  AUTH_REMOTE_URL="$REMOTE_BASE"
fi

# check existing origin
if git remote get-url origin >/dev/null 2>&1; then
  EXISTING_URL="$(git remote get-url origin)"
  echo "Remote 'origin' already exists -> $EXISTING_URL"
  if [ "$FORCE" -eq 1 ]; then
    echo "Overwriting origin with $REMOTE_BASE"
    git remote set-url origin "$AUTH_REMOTE_URL"
  else
    echo "To overwrite the existing origin run: ./git_setup.sh --force"
    echo "If you want to keep existing origin, ensure you have push access or change remote manually."
    exit 0
  fi
else
  echo "Adding remote 'origin' -> $REMOTE_BASE"
  git remote add origin "$AUTH_REMOTE_URL"
fi

# Create a commit if none exist or commit staged changes
if ! git rev-parse --verify --quiet HEAD >/dev/null 2>&1; then
  echo "No commits found. Creating initial commit."
  git add .
  git commit -m "Initial commit"
else
  if [ -n "$(git status --porcelain)" ]; then
    echo "Uncommitted changes detected. Creating a commit."
    git add .
    git commit -m "Update project files"
  else
    echo "Repository already has commits and no staged changes."
  fi
fi

# Ensure branch name is main
git branch -M main || true

echo "Pushing to origin (you may be prompted for credentials)..."
if git push -u origin main; then
  echo "Push successful."
  echo "Remote URL configured: $(git remote get-url origin)"
else
  echo "Push failed. Common fixes:"
  echo " - Ensure the GitHub repo exists and your account has permission to push."
  echo " - If using HTTPS without token, enter your GitHub username and personal access token when prompted."
  echo " - To use a token non-interactively, set GITHUB_TOKEN env var and re-run with --force to reset remote to tokenized URL:"
  echo "     export GITHUB_TOKEN=ghp_xxx"
  echo "     ./git_setup.sh --force"
  exit 1
fi