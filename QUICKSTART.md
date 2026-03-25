# Twitter Guide Dashboard - Quick Start for L P

## TL;DR

```bash
# SSH to IRIS VPS
ssh clawd@187.124.174.137

# Start dashboard
cd /home/clawd/.local/opt/twitter_guide_dashboard
DASHBOARD_PORT=3004 python3 app.py &

# Open in browser
http://187.124.174.137:3004
```

## What This Does

The dashboard gives you a web interface to:
1. **Review** all tweets before they become a guide
2. **Edit** summaries, categories, and URLs
3. **Preview** the final HTML
4. **Deploy** with one click

## How to Use

### 1. Start the Server
```bash
cd /home/clawd/.local/opt/twitter_guide_dashboard
DASHBOARD_PORT=3004 python3 app.py
```

You'll see:
```
🚀 Dashboard running on http://0.0.0.0:3004
```

### 2. Open the Dashboard
- **Local**: http://localhost:3004
- **Remote (IRIS VPS)**: http://187.124.174.137:3004

### 3. Review Your Tweets
You'll see all tweets organized by category:
- 🦅 OpenClaw
- 🤖 Claude
- ⚙️ Infrastructure
- 📌 Other

Each entry shows:
- Summary
- Author and date
- Original link

### 4. Edit (Optional)
Click the ✎ button on any entry to:
- Edit the summary
- Change category
- Update the URL

### 5. Control Inclusion
Use the checkboxes to choose which entries go in the final guide.

Quick buttons:
- **Select All** - Include everything
- **Deselect All** - Start fresh

### 6. Preview
Click **👁️ Preview HTML** to see exactly what the guide will look like.

### 7. Deploy
When satisfied:
1. Click **🚀 Deploy Guide**
2. Confirm the deployment
3. The dashboard will:
   - Generate final HTML
   - Commit to GitHub
   - Deploy to production

Done! Your guide is live.

## Status Indicators

Top of the page shows:
- **Total Entries** - All tweets fetched
- **Included** - Entries going to production
- **Categories** - Number of categories
- **Last Updated** - When entries were refreshed

## Keyboard Shortcuts

None yet, but coming soon:
- `s` - Select all
- `d` - Deselect all
- `p` - Preview
- `Ctrl+Enter` - Deploy

## Troubleshooting

### "Config not found"
You'll see a warning that `/etc/twitter_guide/config.json` doesn't exist. 

To create it, ask your ops person (Vibecoder) to set up:
```
/etc/twitter_guide/config.json
```

With Twitter and Claude API credentials.

### Dashboard won't load
1. Check the server is running: `curl http://localhost:3004`
2. Try a different port: `DASHBOARD_PORT=3005 python3 app.py`

### Can't see entries
1. Check if tweets were fetched: Look at the status bar
2. Run the main pipeline first: `python3 /home/clawd/.local/opt/twitter_guide/twitter_guide.py`
3. The main pipeline fetches tweets; the dashboard just organizes them

### Deploy failed
1. Check git is configured:
   ```bash
   cd ~/hfspweb-prod
   git status
   ```
2. Make sure you have GitHub push access
3. Check the error message (shown in red at bottom)

## Behind the Scenes

**Main Pipeline** (`twitter_guide.py`)
- Runs automatically every Sunday at 10:00 UTC
- Fetches tweets from your Twitter bookmarks
- Processes through Claude
- Saves to `~/.twitter_guide_dashboard_state.json`

**Your Dashboard** (`app.py`)
- Loads the tweets
- Lets you edit them
- Previews the final HTML
- Deploys when ready

Both read from the same config file and write to the same output.

## Files It Uses

- **Config**: `/etc/twitter_guide/config.json` (Twitter & Claude API keys)
- **State**: `~/.twitter_guide_dashboard_state.json` (current entries, edits)
- **Output**: `~/hfspweb-prod/guide.html` (the actual guide)
- **Repo**: `~/hfspweb-prod` (GitHub repo)

## What Can Go Wrong (Probably Won't)

- ✓ Server crashes → Just restart it
- ✓ Browser window closes → Dashboard is still running, just reconnect
- ✓ Network interruption → Try again, state is saved
- ✓ Wrong category → Edit it, no problem
- ✓ Accidentally included something → Uncheck and redeploy

## Questions?

- **Server won't start?** → Check port availability
- **Can't connect?** → Check firewall/network
- **Don't know what a tweet means?** → Click the link to read it
- **Want to remove an entry?** → Uncheck the box
- **Worried about breaking production?** → Preview before deploy!

## Next Steps

1. Connect to IRIS VPS
2. Start the dashboard
3. Browse your tweets
4. Edit a couple entries
5. Preview the HTML
6. Deploy!

Enjoy! 🚀
