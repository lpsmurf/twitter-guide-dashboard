#!/usr/bin/env python3
"""
Twitter Guide Dashboard - Standalone Version
Interactive preview and editing interface for the Twitter → Guide pipeline.
Minimal dependencies - uses only stdlib and requests (via existing setup).
"""

import os
import sys
import json
import logging
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import threading
import time

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s'
)
logger = logging.getLogger(__name__)

# Configuration paths
CONFIG_PATH = "/etc/twitter_guide/config.json"
DASHBOARD_STATE_PATH = Path.home() / '.twitter_guide_dashboard_state.json'
GUIDE_HTML_PATH = Path.home() / 'hfspweb-prod/guide.html'

# Global state
dashboard_state = {"entries": [], "last_updated": None}

def load_config() -> Dict[str, str]:
    """Load configuration from secure JSON file"""
    try:
        with open(CONFIG_PATH, 'r') as f:
            config = json.load(f)
        logger.info("Configuration loaded")
        return config
    except Exception as e:
        logger.error(f"Failed to load config: {e}")
        return {}


def load_dashboard_state() -> Dict[str, Any]:
    """Load dashboard state from file or initialize"""
    global dashboard_state
    if DASHBOARD_STATE_PATH.exists():
        try:
            with open(DASHBOARD_STATE_PATH, 'r') as f:
                dashboard_state = json.load(f)
                logger.info("Dashboard state loaded")
                return dashboard_state
        except Exception as e:
            logger.warning(f"Failed to load dashboard state: {e}")
    
    dashboard_state = {"entries": [], "last_updated": None}
    return dashboard_state


def save_dashboard_state():
    """Persist dashboard state"""
    global dashboard_state
    dashboard_state['last_saved'] = datetime.utcnow().isoformat()
    with open(DASHBOARD_STATE_PATH, 'w') as f:
        json.dump(dashboard_state, f, indent=2, default=str)
    logger.info("Dashboard state saved")


def generate_guide_html(entries: List[Dict[str, Any]]) -> str:
    """Generate clean HTML guide from entries"""
    
    # Group by category
    by_category = {}
    for entry in entries:
        cat = entry.get('category', 'Other')
        if cat not in by_category:
            by_category[cat] = []
        by_category[cat].append(entry)
    
    icons = {
        "OpenClaw": "🦅",
        "Claude": "🤖",
        "Infrastructure": "⚙️",
        "Other": "📌"
    }
    
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>L P's Twitter Guide - OpenClaw, Claude & Infrastructure Resources</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
            background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
            color: #e2e8f0;
            line-height: 1.6;
            padding: 2rem;
        }}
        
        .container {{
            max-width: 1000px;
            margin: 0 auto;
        }}
        
        header {{
            text-align: center;
            margin-bottom: 3rem;
            padding-bottom: 2rem;
            border-bottom: 2px solid #475569;
        }}
        
        h1 {{
            font-size: 2.5rem;
            margin-bottom: 0.5rem;
            color: #f1f5f9;
        }}
        
        .subtitle {{
            font-size: 1.1rem;
            color: #cbd5e1;
            margin-bottom: 1rem;
        }}
        
        .meta {{
            font-size: 0.9rem;
            color: #94a3b8;
        }}
        
        .categories {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 1.5rem;
            margin-bottom: 2rem;
        }}
        
        .category-card {{
            background: rgba(30, 41, 59, 0.8);
            border: 1px solid #475569;
            border-radius: 8px;
            padding: 1rem;
            text-align: center;
        }}
        
        .category-card h3 {{
            margin: 0.5rem 0;
            font-size: 1.1rem;
        }}
        
        .category-count {{
            font-size: 2rem;
            font-weight: bold;
            color: #60a5fa;
            margin: 0.5rem 0;
        }}
        
        .sections {{
            display: grid;
            gap: 2rem;
        }}
        
        .section {{
            background: rgba(30, 41, 59, 0.6);
            border-left: 4px solid #60a5fa;
            border-radius: 8px;
            padding: 2rem;
        }}
        
        .section.claude {{
            border-left-color: #a78bfa;
        }}
        
        .section.infrastructure {{
            border-left-color: #34d399;
        }}
        
        .section.other {{
            border-left-color: #f59e0b;
        }}
        
        .section h2 {{
            font-size: 1.8rem;
            margin-bottom: 1.5rem;
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }}
        
        .entry {{
            background: rgba(15, 23, 42, 0.8);
            border: 1px solid #334155;
            border-radius: 6px;
            padding: 1.5rem;
            margin-bottom: 1rem;
            transition: all 0.3s ease;
        }}
        
        .entry:hover {{
            border-color: #60a5fa;
            box-shadow: 0 0 12px rgba(96, 165, 250, 0.2);
        }}
        
        .entry-text {{
            margin-bottom: 1rem;
            color: #e2e8f0;
            font-size: 1rem;
        }}
        
        .entry-meta {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            font-size: 0.85rem;
            color: #94a3b8;
            flex-wrap: wrap;
            gap: 1rem;
        }}
        
        .entry-author {{
            color: #60a5fa;
        }}
        
        .entry-link {{
            display: inline-block;
            color: #60a5fa;
            text-decoration: none;
            border: 1px solid #60a5fa;
            padding: 0.5rem 1rem;
            border-radius: 4px;
            transition: all 0.3s ease;
            font-size: 0.9rem;
        }}
        
        .entry-link:hover {{
            background: #60a5fa;
            color: #0f172a;
        }}
        
        footer {{
            text-align: center;
            margin-top: 3rem;
            padding-top: 2rem;
            border-top: 2px solid #475569;
            color: #64748b;
            font-size: 0.9rem;
        }}
        
        .empty-state {{
            text-align: center;
            padding: 2rem;
            color: #94a3b8;
        }}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>🧵 L P's Twitter Guide</h1>
            <p class="subtitle">OpenClaw, Claude & Infrastructure Resources</p>
            <div class="meta">
                <p>Last updated: <strong>{datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")}</strong></p>
                <p>Total resources: <strong>{len(entries)}</strong></p>
            </div>
        </header>
        
        <div class="categories">
"""
    
    # Category cards
    for category in sorted(by_category.keys()):
        icon = icons.get(category, "📌")
        count = len(by_category[category])
        html += f"""            <div class="category-card">
                <div class="category-icon">{icon}</div>
                <h3>{category}</h3>
                <div class="category-count">{count}</div>
            </div>
"""
    
    html += """        </div>
        
        <div class="sections">
"""
    
    # Sections
    category_slugs = {
        "OpenClaw": "openclaw",
        "Claude": "claude",
        "Infrastructure": "infrastructure",
        "Other": "other"
    }
    
    for category in sorted(by_category.keys()):
        slug = category_slugs.get(category, category.lower())
        icon = icons.get(category, "📌")
        entries_in_cat = by_category[category]
        
        html += f"""        <section class="section {slug}">
            <h2><span class="section-icon">{icon}</span> {category}</h2>
"""
        
        if not entries_in_cat:
            html += """            <div class="empty-state">No resources in this category yet.</div>
"""
        else:
            for entry in sorted(entries_in_cat, key=lambda e: e['created_at'], reverse=True):
                author = entry.get('author', 'unknown')
                url = entry.get('url', '#')
                summary = entry.get('summary', entry.get('original_text', '')[:200])
                timestamp = entry.get('created_at', '')[:10]
                
                html += f"""            <div class="entry">
                <div class="entry-text">{summary}</div>
                <div class="entry-meta">
                    <span class="entry-author">by @{author}</span>
                    <span>{timestamp}</span>
                    <a href="{url}" target="_blank" class="entry-link">→ View</a>
                </div>
            </div>
"""
        
        html += """        </section>
"""
    
    html += """        </div>
        
        <footer>
            <p>Generated by Twitter → Claude → HTML Guide Dashboard</p>
        </footer>
    </div>
</body>
</html>
"""
    
    return html


class DashboardHandler(BaseHTTPRequestHandler):
    """HTTP request handler for the dashboard"""
    
    def do_GET(self):
        """Handle GET requests"""
        path = urlparse(self.path).path
        query = parse_qs(urlparse(self.path).query)
        
        if path == '/':
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.end_headers()
            with open(Path(__file__).parent / 'templates/index.html', 'rb') as f:
                self.wfile.write(f.read())
        
        elif path == '/api/state':
            self.send_json_response({'status': 'ok', 'entries': dashboard_state.get('entries', [])})
        
        elif path == '/api/preview':
            try:
                entries = [e for e in dashboard_state.get('entries', []) if e.get('included', True)]
                html = generate_guide_html(entries)
                self.send_json_response({'success': True, 'html': html, 'count': len(entries)})
            except Exception as e:
                self.send_json_response({'error': str(e)}, 500)
        
        else:
            self.send_response(404)
            self.end_headers()
    
    def do_POST(self):
        """Handle POST requests"""
        path = urlparse(self.path).path
        
        if path == '/api/deploy':
            try:
                entries = [e for e in dashboard_state.get('entries', []) if e.get('included', True)]
                html = generate_guide_html(entries)
                
                GUIDE_HTML_PATH.parent.mkdir(parents=True, exist_ok=True)
                GUIDE_HTML_PATH.write_text(html)
                logger.info(f"Guide written: {GUIDE_HTML_PATH}")
                
                # Git commit and push
                repo_path = GUIDE_HTML_PATH.parent
                os.chdir(repo_path)
                
                subprocess.run(['git', 'add', 'guide.html'], check=True, capture_output=True)
                result = subprocess.run(['git', 'status', '--porcelain'], capture_output=True, text=True)
                
                if result.stdout.strip():
                    msg = f"Auto-deploy: Twitter guide - {datetime.utcnow().isoformat()}"
                    subprocess.run(['git', 'commit', '-m', msg], check=True, capture_output=True)
                    subprocess.run(['git', 'push', 'origin', 'main'], check=True, capture_output=True)
                    logger.info("Deployed to GitHub")
                
                self.send_json_response({'success': True, 'entries': len(entries), 'message': 'Deployed!'})
            except Exception as e:
                logger.error(f"Deploy error: {e}")
                self.send_json_response({'error': str(e)}, 500)
        
        else:
            self.send_response(404)
            self.end_headers()
    
    def do_PUT(self):
        """Handle PUT requests (edit entries)"""
        path = urlparse(self.path).path
        
        if path.startswith('/api/entry/'):
            tweet_id = path.split('/')[-1]
            content_length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(content_length)
            
            try:
                data = json.loads(body)
                
                for entry in dashboard_state.get('entries', []):
                    if entry['tweet_id'] == tweet_id:
                        if 'summary' in data:
                            entry['summary'] = data['summary']
                        if 'category' in data:
                            entry['category'] = data['category']
                        if 'url' in data:
                            entry['url'] = data['url']
                        if 'included' in data:
                            entry['included'] = data['included']
                        
                        save_dashboard_state()
                        self.send_json_response({'success': True, 'entry': entry})
                        return
                
                self.send_json_response({'error': 'Entry not found'}, 404)
            except Exception as e:
                self.send_json_response({'error': str(e)}, 500)
        else:
            self.send_response(404)
            self.end_headers()
    
    def send_json_response(self, data: Dict, status: int = 200):
        """Send a JSON response"""
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())
    
    def log_message(self, format, *args):
        """Suppress default logging"""
        logger.info(format % args)


def main():
    """Start the server"""
    port = int(os.getenv('DASHBOARD_PORT', 3004))
    
    # Load initial state
    load_dashboard_state()
    
    # Start HTTP server
    server = HTTPServer(('0.0.0.0', port), DashboardHandler)
    logger.info(f"Dashboard running on http://0.0.0.0:{port}")
    logger.info(f"Access at http://localhost:{port}")
    
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        logger.info("Shutdown requested")
        server.shutdown()


if __name__ == '__main__':
    main()
