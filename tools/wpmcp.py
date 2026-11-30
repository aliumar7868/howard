"""Tiny client for a WordPress site's Elementor MCP endpoint.
Reads WP_URL, WP_USER, WP_APP_PASSWORD from the environment. Never hardcode credentials."""
import base64, json, os, time, urllib.request
URL = os.environ['WP_URL'].rstrip('/') + '/wp-json/mcp/mcp-adapter-default-server'
AUTH = 'Basic ' + base64.b64encode(f"{os.environ['WP_USER']}:{os.environ['WP_APP_PASSWORD'].replace(' ', '')}".encode()).decode()
_sid = None
def rpc(body):
    global _sid
    h = {'Authorization': AUTH, 'Content-Type': 'application/json', 'Accept': 'application/json, text/event-stream'}
    if _sid: h['Mcp-Session-Id'] = _sid
    req = urllib.request.Request(URL, data=json.dumps(body).encode(), headers=h, method='POST')
    with urllib.request.urlopen(req, timeout=180) as r:
        _sid = r.headers.get('Mcp-Session-Id') or _sid
        t = r.read().decode()
    return json.loads(t) if t.strip() else {}
def init():
    global _sid
    _sid = None
    rpc({"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"wpmcp","version":"1"}}})
    rpc({"jsonrpc":"2.0","method":"notifications/initialized"})
def tool(name, args):
    for i in range(3):
        try:
            r = rpc({"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":name,"arguments":args}})
            if 'result' in r or 'error' in r: break
        except Exception: pass
        time.sleep(3); init()
    if 'error' in r: return {'_rpc_error': r['error']}
    res = r['result']
    out = res.get('structuredContent')
    if out is None:
        t = res['content'][0]['text']
        try: out = json.loads(t)
        except Exception: out = t
    return {'_is_error': out} if res.get('isError') else out
def ability(name, params):
    return tool('mcp-adapter-execute-ability', {"ability_name": name, "parameters": params})
