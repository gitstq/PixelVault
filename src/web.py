"""
PixelVault - Web UI Server
Lightweight built-in web interface for vault management
Zero external dependencies - pure Python standard library (http.server)
"""

import json
import os
import sys
import base64
import urllib.parse
from http.server import HTTPServer, BaseHTTPRequestHandler
from typing import Optional, Dict, Any
import threading
import webbrowser

from .vault import VaultManager, VaultItem
from .image_processor import ImageProcessor


class VaultWebHandler(BaseHTTPRequestHandler):
    """HTTP request handler for PixelVault web UI."""

    vault: Optional[VaultManager] = None
    password: str = ""
    host: str = "localhost"
    port: int = 8420

    def log_message(self, format, *args):
        """Suppress default logging."""
        pass

    def _send_json(self, data: Dict[str, Any], status: int = 200):
        """Send JSON response."""
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False).encode('utf-8'))

    def _send_html(self, html: str, status: int = 200):
        """Send HTML response."""
        self.send_response(status)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(html.encode('utf-8'))

    def _read_body(self) -> bytes:
        """Read request body."""
        content_length = int(self.headers.get('Content-Length', 0))
        return self.rfile.read(content_length)

    def do_GET(self):
        """Handle GET requests."""
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        if path == '/' or path == '/index.html':
            self._send_html(self._get_index_html())
        elif path == '/api/status':
            self._send_json({
                'loaded': self.vault is not None,
                'item_count': self.vault.item_count if self.vault else 0,
            })
        elif path == '/api/items':
            if not self.vault:
                self._send_json({'error': 'Vault not unlocked'}, 401)
                return
            items = [item.to_dict() for item in self.vault.items.values()]
            self._send_json({'items': items, 'total': len(items)})
        elif path == '/api/stats':
            if not self.vault:
                self._send_json({'error': 'Vault not unlocked'}, 401)
                return
            self._send_json(self.vault.get_stats())
        elif path.startswith('/api/export/'):
            item_id = path.split('/')[-1]
            if not self.vault or item_id not in self.vault.items:
                self._send_json({'error': 'Item not found'}, 404)
                return
            item = self.vault.items[item_id]
            import tempfile
            with tempfile.NamedTemporaryFile(suffix='.img', delete=False) as tmp:
                tmp_path = tmp.name
            if self.vault.export_image(item_id, tmp_path, self.password):
                with open(tmp_path, 'rb') as f:
                    data = f.read()
                os.unlink(tmp_path)
                self.send_response(200)
                self.send_header('Content-Type', 'application/octet-stream')
                self.send_header('Content-Disposition',
                                 f'attachment; filename="{item.original_name}"')
                self.send_header('Content-Length', str(len(data)))
                self.end_headers()
                self.wfile.write(data)
            else:
                os.unlink(tmp_path) if os.path.exists(tmp_path) else None
                self._send_json({'error': 'Export failed'}, 500)
        else:
            self._send_json({'error': 'Not found'}, 404)

    def do_POST(self):
        """Handle POST requests."""
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        try:
            body = json.loads(self._read_body())
        except Exception:
            self._send_json({'error': 'Invalid JSON'}, 400)
            return

        if path == '/api/unlock':
            vault_path = body.get('vault_path', '')
            password = body.get('password', '')
            if not vault_path or not password:
                self._send_json({'error': 'Missing vault_path or password'}, 400)
                return

            vault_path = os.path.expanduser(vault_path)
            if not VaultManager.is_vault(vault_path):
                self._send_json({'error': 'Not a valid PixelVault'}, 400)
                return

            vault = VaultManager(vault_path)
            if vault.unlock(password):
                VaultWebHandler.vault = vault
                VaultWebHandler.password = password
                self._send_json({'success': True, 'items': vault.item_count})
            else:
                self._send_json({'error': 'Wrong password'}, 401)

        elif path == '/api/create':
            vault_path = body.get('vault_path', '')
            password = body.get('password', '')
            if not vault_path or not password:
                self._send_json({'error': 'Missing parameters'}, 400)
                return

            vault_path = os.path.expanduser(vault_path)
            vault = VaultManager(vault_path)
            if vault.create_vault(password):
                VaultWebHandler.vault = vault
                VaultWebHandler.password = password
                self._send_json({'success': True})
            else:
                self._send_json({'error': 'Failed to create vault'}, 500)

        elif path == '/api/import':
            if not self.vault:
                self._send_json({'error': 'Vault not unlocked'}, 401)
                return

            file_path = body.get('file_path', '')
            name = body.get('name', '')
            tags = body.get('tags', [])

            file_path = os.path.expanduser(file_path)
            if not os.path.isfile(file_path):
                self._send_json({'error': 'File not found'}, 404)
                return

            item = self.vault.import_image(file_path, self.password, name=name, tags=tags)
            if item:
                self._send_json({'success': True, 'item': item.to_dict()})
            else:
                self._send_json({'error': 'Import failed'}, 500)

        elif path == '/api/remove':
            if not self.vault:
                self._send_json({'error': 'Vault not unlocked'}, 401)
                return

            item_id = body.get('item_id', '')
            if self.vault.remove_item(item_id):
                self._send_json({'success': True})
            else:
                self._send_json({'error': 'Remove failed'}, 500)

        elif path == '/api/search':
            if not self.vault:
                self._send_json({'error': 'Vault not unlocked'}, 401)
                return

            query = body.get('query', '')
            results = self.vault.search(query)
            self._send_json({
                'results': [item.to_dict() for item in results],
                'total': len(results),
            })

        elif path == '/api/tags/add':
            if not self.vault:
                self._send_json({'error': 'Vault not unlocked'}, 401)
                return
            item_id = body.get('item_id', '')
            tag = body.get('tag', '')
            if self.vault.add_tag(item_id, tag):
                self._send_json({'success': True})
            else:
                self._send_json({'error': 'Failed to add tag'}, 500)

        elif path == '/api/tags/remove':
            if not self.vault:
                self._send_json({'error': 'Vault not unlocked'}, 401)
                return
            item_id = body.get('item_id', '')
            tag = body.get('tag', '')
            if self.vault.remove_tag(item_id, tag):
                self._send_json({'success': True})
            else:
                self._send_json({'error': 'Failed to remove tag'}, 500)

        else:
            self._send_json({'error': 'Not found'}, 404)

    @staticmethod
    def _get_index_html() -> str:
        """Generate the web UI HTML."""
        return '''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>PixelVault - Image Encryption Vault</title>
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;background:#0f0f1a;color:#e0e0e0;min-height:100vh}
.header{background:linear-gradient(135deg,#1a1a2e,#16213e);padding:20px 30px;border-bottom:1px solid #2a2a4a;display:flex;align-items:center;justify-content:space-between}
.header h1{font-size:24px;background:linear-gradient(90deg,#00d4ff,#7b2ff7);-webkit-background-clip:text;-webkit-text-fill-color:transparent}
.header .badge{background:#2a2a4a;padding:4px 12px;border-radius:12px;font-size:12px;color:#888}
.container{max-width:1200px;margin:0 auto;padding:20px}
.card{background:#1a1a2e;border:1px solid #2a2a4a;border-radius:12px;padding:20px;margin-bottom:16px}
.card h2{font-size:16px;color:#00d4ff;margin-bottom:12px}
.btn{background:linear-gradient(135deg,#00d4ff,#7b2ff7);color:#fff;border:none;padding:8px 20px;border-radius:8px;cursor:pointer;font-size:14px;transition:opacity .2s}
.btn:hover{opacity:.85}
.btn-sm{padding:5px 12px;font-size:12px}
.btn-danger{background:linear-gradient(135deg,#ff4757,#ff6b81)}
.btn-outline{background:transparent;border:1px solid #2a2a4a;color:#888}
.btn-outline:hover{border-color:#00d4ff;color:#00d4ff}
input[type="text"],input[type="password"]{background:#0f0f1a;border:1px solid #2a2a4a;color:#e0e0e0;padding:8px 12px;border-radius:8px;width:100%;font-size:14px}
input:focus{outline:none;border-color:#00d4ff}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:16px}
.item-card{background:#1a1a2e;border:1px solid #2a2a4a;border-radius:12px;padding:16px;transition:border-color .2s}
.item-card:hover{border-color:#00d4ff}
.item-card h3{font-size:14px;margin-bottom:8px;color:#fff}
.item-card .meta{font-size:12px;color:#666;margin-bottom:8px}
.tag{display:inline-block;background:#2a2a4a;color:#00d4ff;padding:2px 8px;border-radius:10px;font-size:11px;margin:2px}
.stats{display:flex;gap:20px;flex-wrap:wrap}
.stat{text-align:center;flex:1;min-width:100px}
.stat .value{font-size:28px;font-weight:bold;background:linear-gradient(90deg,#00d4ff,#7b2ff7);-webkit-background-clip:text;-webkit-text-fill-color:transparent}
.stat .label{font-size:12px;color:#666;margin-top:4px}
.hidden{display:none}
.form-row{display:flex;gap:12px;margin-bottom:12px;align-items:center}
.form-row label{min-width:100px;font-size:13px;color:#888}
.search-bar{display:flex;gap:8px;margin-bottom:16px}
.search-bar input{flex:1}
.empty{text-align:center;padding:40px;color:#444}
.empty .icon{font-size:48px;margin-bottom:12px}
#login-screen,#main-screen{transition:opacity .3s}
</style>
</head>
<body>
<div class="header">
  <h1>🔒 PixelVault</h1>
  <span class="badge">v1.0.0 | AES-256-GCM</span>
</div>
<div class="container">
  <div id="login-screen">
    <div class="card" style="max-width:400px;margin:60px auto">
      <h2>🔐 Unlock Vault</h2>
      <div class="form-row"><label>Vault Path</label><input type="text" id="vault-path" placeholder="~/my-vault"></div>
      <div class="form-row"><label>Password</label><input type="password" id="vault-password" placeholder="Master password"></div>
      <div style="display:flex;gap:8px;margin-top:16px">
        <button class="btn" onclick="unlockVault()">🔓 Unlock</button>
        <button class="btn btn-outline" onclick="createVault()">✨ Create New</button>
      </div>
    </div>
  </div>
  <div id="main-screen" class="hidden">
    <div class="card">
      <div class="search-bar">
        <input type="text" id="search-input" placeholder="🔍 Search by name or tag..." oninput="searchItems()">
        <button class="btn btn-sm" onclick="showImportDialog()">📥 Import</button>
        <button class="btn btn-sm btn-outline" onclick="refreshItems()">🔄 Refresh</button>
      </div>
    </div>
    <div id="stats-bar" class="card">
      <div class="stats" id="stats-content"></div>
    </div>
    <div id="items-grid" class="grid"></div>
    <div id="empty-state" class="empty hidden">
      <div class="icon">🖼️</div>
      <p>No images in vault</p>
    </div>
  </div>
  <div id="import-dialog" class="hidden" style="position:fixed;top:0;left:0;right:0;bottom:0;background:rgba(0,0,0,.7);display:flex;align-items:center;justify-content:center;z-index:100">
    <div class="card" style="max-width:400px;width:90%">
      <h2>📥 Import Image</h2>
      <div class="form-row"><label>File Path</label><input type="text" id="import-path" placeholder="/path/to/image.png"></div>
      <div class="form-row"><label>Name</label><input type="text" id="import-name" placeholder="Optional name"></div>
      <div class="form-row"><label>Tags</label><input type="text" id="import-tags" placeholder="tag1, tag2"></div>
      <div style="display:flex;gap:8px;margin-top:16px">
        <button class="btn" onclick="importImage()">Import</button>
        <button class="btn btn-outline" onclick="hideImportDialog()">Cancel</button>
      </div>
    </div>
  </div>
</div>
<script>
const API = '';
let currentItems = [];

async function api(path, method='GET', body=null) {
  const opts = {method, headers:{'Content-Type':'application/json'}};
  if (body) opts.body = JSON.stringify(body);
  const res = await fetch(API + path, opts);
  return res.json();
}

async function unlockVault() {
  const path = document.getElementById('vault-path').value;
  const pw = document.getElementById('vault-password').value;
  if (!path || !pw) return alert('Please fill in all fields');
  const data = await api('/api/unlock', 'POST', {vault_path:path, password:pw});
  if (data.error) return alert(data.error);
  document.getElementById('login-screen').classList.add('hidden');
  document.getElementById('main-screen').classList.remove('hidden');
  await refreshItems();
}

async function createVault() {
  const path = document.getElementById('vault-path').value;
  const pw = document.getElementById('vault-password').value;
  if (!path || !pw) return alert('Please fill in all fields');
  const data = await api('/api/create', 'POST', {vault_path:path, password:pw});
  if (data.error) return alert(data.error);
  document.getElementById('login-screen').classList.add('hidden');
  document.getElementById('main-screen').classList.remove('hidden');
}

async function refreshItems() {
  const [items, stats] = await Promise.all([api('/api/items'), api('/api/stats')]);
  currentItems = items.items || [];
  renderItems(currentItems);
  renderStats(stats);
}

function renderItems(items) {
  const grid = document.getElementById('items-grid');
  const empty = document.getElementById('empty-state');
  if (!items.length) { grid.innerHTML=''; empty.classList.remove('hidden'); return; }
  empty.classList.add('hidden');
  grid.innerHTML = items.map(item => `
    <div class="item-card">
      <h3>${esc(item.name)}</h3>
      <div class="meta">${item.format} · ${formatSize(item.size)} · ${item.width}x${item.height}</div>
      <div>${(item.tags||[]).map(t=>`<span class="tag">${esc(t)}</span>`).join('')}</div>
      <div style="margin-top:8px;display:flex;gap:6px">
        <button class="btn btn-sm" onclick="exportItem('${item.id}','${esc(item.original_name)}')">📤 Export</button>
        <button class="btn btn-sm btn-danger" onclick="removeItem('${item.id}','${esc(item.name)}')">🗑️</button>
      </div>
    </div>
  `).join('');
}

function renderStats(stats) {
  document.getElementById('stats-content').innerHTML = `
    <div class="stat"><div class="value">${stats.total_items}</div><div class="label">Images</div></div>
    <div class="stat"><div class="value">${stats.total_size_formatted}</div><div class="label">Total Size</div></div>
    <div class="stat"><div class="value">${(stats.tags||[]).length}</div><div class="label">Tags</div></div>
  `;
}

async function searchItems() {
  const q = document.getElementById('search-input').value;
  if (!q) return refreshItems();
  const data = await api('/api/search', 'POST', {query:q});
  renderItems(data.results || []);
}

function showImportDialog() { document.getElementById('import-dialog').classList.remove('hidden'); }
function hideImportDialog() { document.getElementById('import-dialog').classList.add('hidden'); }

async function importImage() {
  const path = document.getElementById('import-path').value;
  const name = document.getElementById('import-name').value;
  const tags = document.getElementById('import-tags').value.split(',').map(t=>t.trim()).filter(Boolean);
  if (!path) return alert('Please enter file path');
  const data = await api('/api/import', 'POST', {file_path:path, name, tags});
  if (data.error) return alert(data.error);
  hideImportDialog();
  await refreshItems();
}

function exportItem(id, name) { window.open('/api/export/'+id, '_blank'); }

async function removeItem(id, name) {
  if (!confirm('Remove "'+name+'"?')) return;
  const data = await api('/api/remove', 'POST', {item_id:id});
  if (data.error) return alert(data.error);
  await refreshItems();
}

function esc(s) { const d=document.createElement('div'); d.textContent=s; return d.innerHTML; }
function formatSize(b) { if(b<1024)return b+'B'; if(b<1048576)return(b/1024).toFixed(1)+'KB'; return(b/1048576).toFixed(1)+'MB'; }
</script>
</body>
</html>'''


def start_web_server(vault_path: str = "", password: str = "",
                     host: str = "localhost", port: int = 8420,
                     open_browser: bool = True):
    """Start the PixelVault web server."""
    VaultWebHandler.host = host
    VaultWebHandler.port = port

    if vault_path and password:
        vault_path = os.path.expanduser(vault_path)
        vault = VaultManager(vault_path)
        if vault.unlock(password):
            VaultWebHandler.vault = vault
            VaultWebHandler.password = password
            print(f"  ✅ Vault unlocked: {vault.item_count} items")
        else:
            print("  ❌ Wrong password. You can unlock via web UI.")

    server = HTTPServer((host, port), VaultWebHandler)
    url = f"http://{host}:{port}"

    print(f"\n  🌐 PixelVault Web UI running at: {url}")
    if open_browser:
        threading.Timer(0.5, lambda: webbrowser.open(url)).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print(f"\n  👋 Server stopped.")
        server.server_close()
