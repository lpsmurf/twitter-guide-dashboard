# 🧵 Twitter Guide Dashboard - START HERE

Welcome, L P! This guide will get you up and running in 2 minutes.

## What Is This?

An interactive web dashboard that lets you:
1. **Review** tweets before they become a guide
2. **Edit** summaries and categories
3. **Preview** the final HTML
4. **Deploy** with one click

## 30-Second Setup

```bash
# Connect to IRIS VPS
ssh clawd@187.124.174.137

# Run the dashboard
cd /home/clawd/.local/opt/twitter_guide_dashboard
DASHBOARD_PORT=3004 python3 app.py &

# Open in your browser
http://187.124.174.137:3004
```

That's it! You're ready to go.

## What You'll See

- **🦅 OpenClaw entries** - All OpenClaw-related tweets
- **🤖 Claude entries** - Claude AI resources
- **⚙️ Infrastructure** - Infrastructure/DevOps content
- **📌 Other** - Everything else

Each entry shows:
- Summary text
- Author and date
- Link to original tweet
- Status indicators

## What You Can Do

### Review
Scroll through all tweets organized by category. Click the link icon (↗) to read the original tweet.

### Edit
Click the ✎ button on any entry to:
- Change the summary text
- Move to a different category
- Update the URL

### Control
Use the checkboxes to decide which entries go in the final guide.

### Preview
Click **👁️ Preview HTML** to see exactly what the published guide will look like.

### Deploy
When happy with your edits:
1. Click **🚀 Deploy Guide**
2. Confirm the deployment
3. Done! Your guide is live.

## Keyboard Shortcuts (Coming Soon)

- `S` - Select all entries
- `D` - Deselect all entries
- `P` - Preview HTML
- `Ctrl+Enter` - Deploy

## Common Tasks

### "I want to edit an entry"
1. Click the ✎ button next to the entry
2. Update the summary, category, or URL
3. Click "Save Changes"
4. Done!

### "I want to hide an entry"
1. Uncheck the checkbox next to it
2. It won't appear in the preview or final guide
3. Check it again to include it

### "I want to see all entries"
Click the **Select All** button in the sidebar.

### "I want to start fresh"
Click the **Deselect All** button.

### "I want to see the final guide"
Click **👁️ Preview HTML** to see it in a modal.

### "I'm ready to go live"
1. Click **🚀 Deploy Guide**
2. Read the confirmation message
3. Click **OK**
4. Wait a few seconds...
5. ✅ Your guide is deployed!

## Troubleshooting

### "The dashboard won't load"
Try `curl http://localhost:3004` in a terminal. If it fails:
- Check the server is running: `ps aux | grep app.py`
- Try a different port: `DASHBOARD_PORT=3005 python3 app.py &`

### "I see no entries"
The main pipeline needs to run first (automated weekly on Sundays).

To trigger manually:
```bash
python3 /home/clawd/.local/opt/twitter_guide/twitter_guide.py
```

Then refresh the dashboard.

### "Can't deploy"
1. Check git is set up: `cd ~/hfspweb-prod && git status`
2. Make sure you have GitHub push access
3. Check the error message (shown in red)

### "I made a mistake"
Don't worry! You can:
- Undo changes → Just reload the page (unsaved edits are lost)
- Rollback → `cd ~/hfspweb-prod && git revert <commit>`

## File Organization

Here's what's in this directory:

| File | Purpose |
|------|---------|
| `app.py` | Backend server (Python) |
| `templates/index.html` | Frontend UI (HTML/CSS/JS) |
| `QUICKSTART.md` | Quick reference (what you're reading) |
| `README.md` | Full technical guide |
| `DEPLOYMENT.md` | Setup and operations |
| `MANIFEST.md` | Complete specification |
| `run.sh` | Startup helper script |

**Read**: START_HERE.md (this file) ← You are here  
**Then**: QUICKSTART.md (quick reference)  
**For details**: README.md or DEPLOYMENT.md

## Architecture (If You Care)

```
Browser (you)
    ↓
Dashboard Server (app.py)
    ↓
State File (~/.twitter_guide_dashboard_state.json)
    ↓ On Deploy
GitHub + Production
```

Super simple. Everything is local. No external services except GitHub.

## Integration with Main Pipeline

**Main Pipeline** (`twitter_guide.py`)
- Runs automatically every Sunday at 10:00 UTC
- Fetches your Twitter bookmarks
- Processes through Claude
- Saves to the state file

**This Dashboard**
- Loads entries from the state file
- Lets you edit them
- Saves back to the state file
- Deploys when you say "go"

They work together seamlessly.

## Questions?

- **How do I restart?** Just run `python3 app.py` again
- **How do I stop?** Press `Ctrl+C` or `pkill -f app.py`
- **Will I lose my edits?** No, they're saved to `~/.twitter_guide_dashboard_state.json`
- **What if something breaks?** Reload the page, try again
- **Can I use this offline?** No, it needs the server running
- **Can multiple people edit?** Not designed for that (can be added)

## Next Steps

1. **Open the dashboard**: http://187.124.174.137:3004
2. **Review a few entries** - Click the links, understand what's there
3. **Edit one entry** - Click ✎, change the summary, save
4. **Preview the HTML** - Click 👁️, see what it looks like
5. **Deploy a test** - Click 🚀 to go live (you can always re-deploy)

You got this! 🚀

---

**Lost?** → Read QUICKSTART.md  
**Confused?** → Read README.md  
**Need details?** → Read DEPLOYMENT.md  
**Want specs?** → Read MANIFEST.md  

**Support**: Ask Vibecoder (the ops engineer)
