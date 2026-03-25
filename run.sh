#!/bin/bash
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Configuration
PORT="${DASHBOARD_PORT:-3004}"

echo "🚀 Twitter Guide Dashboard"
echo "=========================="
echo ""

# Check config
if [ ! -f "/etc/twitter_guide/config.json" ]; then
    echo "⚠️  WARNING: /etc/twitter_guide/config.json not found"
    echo "   The dashboard will need this for full functionality."
    echo ""
fi

# Start server
echo "✓ Starting server on http://0.0.0.0:$PORT"
echo "  Local: http://localhost:$PORT"
echo ""
echo "Press Ctrl+C to stop."
echo ""

export DASHBOARD_PORT=$PORT
python3 app.py
