# Twitter Guide Dashboard - Deployment Guide

## Quick Start

### Local Development

```bash
cd /home/clawd/.local/opt/twitter_guide_dashboard
DASHBOARD_PORT=3004 python3 app.py
```

Access at: `http://localhost:3004`

### Production on IRIS VPS

```bash
# SSH to IRIS VPS
ssh clawd@187.124.174.137

# Run dashboard
cd /home/clawd/.local/opt/twitter_guide_dashboard
DASHBOARD_PORT=3004 python3 app.py &
```

Access at: `http://187.124.174.137:3004`

## Architecture

```
┌─────────────────────────────────────────┐
│  Browser (L P's Workstation)            │
│  http://localhost:3004 or VPS:3004      │
└────────────┬────────────────────────────┘
             │
             │ HTTP
             ▼
┌─────────────────────────────────────────┐
│  Dashboard Server (app.py)              │
│  - Standalone Python HTTP Server        │
│  - No external frameworks               │
│  - Runs on IRIS VPS (187.124.174.137)   │
└────────┬────────────────────┬───────────┘
         │                    │
         │ Reads/Writes       │ Reads
         ▼                    ▼
    Dashboard State      Config File
  ~/.twitter_guide_     /etc/twitter_guide/
  dashboard_state.json  config.json
         │
         │ On Deploy
         ▼
    guide.html ──────────────┐
    (~/hfspweb-prod/)        │
                             │ Git commit & push
                             ▼
                      GitHub Repository
                      (Production)
```

## Features

### Dashboard Interface
- **Real-time Entry Display** - Browse all fetched tweets
- **Category Organization** - View tweets grouped by category
- **Edit Capabilities** - Modify summaries, categories, and URLs
- **Preview Generation** - See final HTML before deployment
- **Status Tracking** - Count entries, check categories

### Entry Management
- **Include/Exclude** - Checkbox to control which entries go to production
- **Bulk Operations** - Select All / Deselect All buttons
- **Edit Modal** - Click ✎ to edit any entry
  - Summary text
  - Category assignment
  - URL override

### Deployment
- **One-Click Deploy** - Generate HTML → Git commit → Push to GitHub
- **Preview Before Deploy** - Modal showing final HTML
- **Confirmation Required** - Prevents accidental deployments

## API Endpoints

| Method | Path | Purpose |
|--------|------|---------|
| `GET` | `/` | Dashboard UI |
| `GET` | `/api/state` | Get current dashboard state |
| `GET` | `/api/preview` | Generate HTML preview |
| `POST` | `/api/deploy` | Deploy to production |
| `PUT` | `/api/entry/<tweet_id>` | Update entry |

## State Management

### Dashboard State File
Location: `~/.twitter_guide_dashboard_state.json`

Structure:
```json
{
  "entries": [
    {
      "tweet_id": "1234567890",
      "original_text": "Full tweet text...",
      "summary": "Edited summary...",
      "category": "Claude",
      "author": "username",
      "url": "https://...",
      "created_at": "2026-03-25T...",
      "included": true
    }
  ],
  "last_updated": "2026-03-25T...",
  "last_saved": "2026-03-25T..."
}
```

### Key Points
- **Persistent** - Survives server restart
- **Editable** - Can be modified directly if needed
- **Automatic Saves** - Updated on every change
- **Backward Compatible** - Works with main pipeline

## Configuration

### Required File
Location: `/etc/twitter_guide/config.json`

```json
{
  "twitter_bearer_token": "YOUR_BEARER_TOKEN",
  "claude_api_key": "YOUR_CLAUDE_KEY",
  "twitter_username": "lp_twitter_handle"
}
```

### Getting Credentials

**Twitter API v2 Bearer Token:**
1. Go to https://developer.twitter.com
2. Create/access your application
3. Navigate to Keys & Tokens
4. Copy the Bearer Token

**Claude API Key:**
1. Go to https://console.anthropic.com
2. Navigate to API Keys
3. Create or copy your API key

## Troubleshooting

### Dashboard won't start
```bash
# Check port availability
lsof -i :3004

# Try different port
DASHBOARD_PORT=3005 python3 app.py
```

### Can't access from remote
```bash
# Check if server is listening on all interfaces
netstat -tuln | grep 3004

# Should show: 0.0.0.0:3004
```

### Config not found
```bash
# Create directory if needed
mkdir -p /etc/twitter_guide

# Create config (requires API credentials)
sudo cat > /etc/twitter_guide/config.json << 'EOF'
{
  "twitter_bearer_token": "...",
  "claude_api_key": "...",
  "twitter_username": "..."
}
EOF

# Set permissions
sudo chown clawd:clawd /etc/twitter_guide/config.json
sudo chmod 600 /etc/twitter_guide/config.json
```

### Deploy fails
Check git configuration:
```bash
cd ~/hfspweb-prod
git config --global user.name "Vibecoder"
git config --global user.email "vibecoder@hfsp.cloud"
git remote -v  # Should show GitHub origin
```

## Security Notes

### File Permissions
```bash
# Dashboard state (user-readable)
chmod 600 ~/.twitter_guide_dashboard_state.json

# Config file (protect API keys)
sudo chmod 600 /etc/twitter_guide/config.json
sudo chown clawd:clawd /etc/twitter_guide/config.json
```

### Network Access
- Runs on `0.0.0.0:3004` (all interfaces)
- No authentication (assumes local/VPS network)
- Use firewall to restrict access if needed

```bash
# Restrict to local only
ufw allow from 127.0.0.1 to any port 3004
```

### API Credentials
- Stored in `/etc/twitter_guide/config.json`
- Never committed to git
- File permissions prevent unauthorized read
- In-memory only during operation

## Systemd Service (Optional)

Create `/etc/systemd/system/twitter-guide-dashboard.service`:

```ini
[Unit]
Description=Twitter Guide Dashboard
After=network.target

[Service]
Type=simple
User=clawd
WorkingDirectory=/home/clawd/.local/opt/twitter_guide_dashboard
ExecStart=/usr/bin/python3 /home/clawd/.local/opt/twitter_guide_dashboard/app.py
Restart=always
RestartSec=10
Environment="DASHBOARD_PORT=3004"
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl daemon-reload
sudo systemctl enable --now twitter-guide-dashboard
sudo systemctl status twitter-guide-dashboard

# View logs
journalctl -u twitter-guide-dashboard -f
```

## Integration Points

### With Main Pipeline (`twitter_guide.py`)
- **Shared Config** - Both use `/etc/twitter_guide/config.json`
- **Shared Output** - Both write to `~/hfspweb-prod/guide.html`
- **Shared Git Repo** - Both commit to the same GitHub repo

### Workflow
1. **Main Pipeline** (automated weekly)
   - Fetches fresh tweets
   - Processes through Claude
   - Auto-deploys latest guide

2. **Dashboard** (manual, on-demand)
   - Loads latest entries
   - Allows editing and refinement
   - Redeploys with custom changes

### Best Practices
- Use dashboard after pipeline runs for refinement
- Edit entries before final deployment
- Preview before deploying
- Check git history: `cd ~/hfspweb-prod && git log --oneline`

## Monitoring

### Check Server Status
```bash
# Is it running?
curl http://localhost:3004

# Check port
lsof -i :3004

# View logs (if systemd)
journalctl -u twitter-guide-dashboard
```

### Performance
- Single-threaded HTTP server
- Suitable for manual dashboard use
- ~50-100ms per request
- Memory: ~5-10MB

### Uptime
- No persistence required beyond state file
- Can be restarted anytime
- State survives restart
- Safe to stop/start

## Development Notes

### File Structure
```
/home/clawd/.local/opt/twitter_guide_dashboard/
├── app.py              # Main server (stdlib + JSON only)
├── templates/
│   └── index.html      # Frontend UI (HTML/CSS/JS)
├── run.sh              # Startup script
├── requirements.txt    # Dependencies (reference only)
├── README.md           # User guide
├── DEPLOYMENT.md       # This file
└── .gitignore         # Git ignore patterns
```

### Minimal Dependencies
- `python3` (stdlib only - no external packages)
- `git` (for commits)
- `curl` or similar (for testing)

The dashboard is intentionally simple:
- No frameworks
- No build process
- Pure stdlib Python
- Plain HTML/CSS/JS frontend

### Code Organization
- **Backend** (`app.py`): HTTP server, state management, deployment
- **Frontend** (`index.html`): UI, client-side interactions, API calls
- No separation of concerns needed for this simple tool

## Future Enhancements

Potential improvements (not required for MVP):
- [ ] Drag-and-drop reordering
- [ ] Bulk category editing
- [ ] URL validation
- [ ] Tweet preview (embedded)
- [ ] Undo/rollback
- [ ] Edit history
- [ ] User authentication
- [ ] Multiple user roles

For now, the dashboard focuses on core functionality: edit, preview, deploy.
