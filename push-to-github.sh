#!/bin/bash
# push-to-github.sh - Complete the GitHub setup for twitter-guide-dashboard
# 
# Prerequisites:
# 1. GitHub repo must already exist at: https://github.com/lpsmurf/twitter-guide-dashboard
# 2. SSH key (id_github) configured in ~/.ssh/config
# 3. SSH authentication to GitHub verified
#
# This script pushes all committed code to GitHub

set -e

REPO_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
REPO_NAME="twitter-guide-dashboard"
GITHUB_REPO="git@github.com:lpsmurf/twitter-guide-dashboard.git"

echo "🚀 Pushing $REPO_NAME to GitHub..."
echo "📍 Repository: $GITHUB_REPO"
echo ""

cd "$REPO_DIR"

# Verify git is configured
if ! git remote get-url origin > /dev/null 2>&1; then
    echo "❌ Git remote 'origin' not configured"
    exit 1
fi

# Verify SSH key works
echo "🔐 Verifying SSH authentication..."
if ! ssh -T git@github.com &>/dev/null; then
    # Expected: returns error code 1 but shows "successfully authenticated"
    if ssh -T git@github.com 2>&1 | grep -q "successfully authenticated"; then
        echo "✅ SSH authenticated as $(ssh -T git@github.com 2>&1 | grep -oP 'Hi \K[^!]*')"
    else
        echo "❌ SSH authentication failed"
        exit 1
    fi
fi

# Check git status
UNCOMMITTED=$(git status --porcelain)
if [ -n "$UNCOMMITTED" ]; then
    echo "⚠️  Warning: Uncommitted changes detected:"
    echo "$UNCOMMITTED"
    echo ""
    read -p "Continue anyway? (y/N) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# Push to GitHub
echo "📤 Pushing commits to GitHub..."
git push -u origin master

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Successfully pushed to GitHub!"
    echo ""
    echo "Repository URL: https://github.com/lpsmurf/$REPO_NAME"
    echo "Branch: master"
    echo ""
    echo "Quick verification:"
    echo "  1. Visit: https://github.com/lpsmurf/$REPO_NAME"
    echo "  2. Verify files are visible (app.py, templates/, README.md, etc.)"
    echo "  3. Check commit message and author"
else
    echo "❌ Push failed"
    exit 1
fi
