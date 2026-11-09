#!/bin/bash
# Double-click this file in Finder (or run it in Terminal) to authenticate & push to GitHub
cd "/Users/Shared/bl-creator/bl.marketing" || exit 1
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"

echo "=================================================================="
echo "  An Hạnh Ba Làng — GitHub Sync & Push (junis216/bl.marketing)"
echo "=================================================================="
git status -s
echo "Current branch & latest commit:"
git log -n 1 --oneline

echo ""
echo "[1/2] Checking GitHub authentication..."
if command -v gh >/dev/null 2>&1; then
  if ! gh auth status >/dev/null 2>&1; then
    echo "Logging in via GitHub CLI (browser OAuth)..."
    gh auth login --hostname github.com --git-protocol https --web
  fi
  gh auth setup-git
fi

echo ""
echo "[2/2] Pushing branch 'main' to origin (https://github.com/junis216/bl.marketing.git)..."
git push -u origin main

echo ""
echo "=================================================================="
echo "  Done! Press Enter to close this window."
echo "=================================================================="
read -r
