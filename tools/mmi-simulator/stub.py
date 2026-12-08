import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import asyncio, base64, hashlib, json, re, struct, threading, time, os
from http.server import BaseHTTPRequestHandler, HTTPServer
import world
H0 = os.path.dirname(os.path.abspath(__file__))
SERVICES = json.load(open(H0 + '/services.json'))
open(H0 + '/stub.pid', 'w').write(str(os.getpid()))
LOG = open(H0 + '/requests.jsonl', 'a', buffering=1)
MIN = json.load(open(H0 + '/minimal_bodies.json'))
NAMES = [n[:-len('Serializer')] for n in json.load(open(H0 + '/typenames.json'))]
SVCS = set()
def svc_key(s): return s.strip('/').replace('/', '').lower()
def owner(tn):
    low = tn.lower()
    if not low.startswith('fwgenerated'): return None
    rest = low[len('fwgenerated'):]
    best = None
    for s in SVCS:
        if rest.startswith(svc_key(s)) and (best is None or len(svc_key(s)) > len(svc_key(best))): best = s
    return best
def types_of(svc): return [n for n in NAMES if owner(n) == svc]
def root_listing(svc):
    paths = set()
    for n in types_of(svc):
        m = re.match(r'^([a-z0-9]+?)object(listpage)?$', n.lower()[len('fwgenerated') + len(svc_key(svc)):])
        if m: paths |= {'/' + m.group(1), '/' + m.group(1) + 's'}
    return sorted(paths) or ['/_none']
def find_type(svc, seg, item):
    c = [seg.lower()] + ([seg.lower()[:-1]] if seg.lower().endswith('s') else []) + ([seg.lower()[:-2]] if seg.lower().endswith('es') else [])
    for x in c:
        want = 'fwgenerated' + svc_key(svc) + x + ('object' if item else 'objectlistpage')
        for n in NAMES:
            if n.lower() == want: return n
    return None
def match(obj, body):
    srch = (body or {}).get('search') or {} if isinstance(body, dict) else {}
    return all(str(obj.get(k)) == str(v) for k, v in srch.items() if k in obj)
def body_for(svc, path, rb):
    if path in ('/', ''): return root_listing(svc)
    parts = [p for p in path.split('/') if p]; seg = parts[0]; ident = parts[1] if len(parts) > 1 else None
    fn = world.OVERRIDES.get((svc, seg))
    if fn:
        v = fn(rb, ident)
        if ident is None: return world.page([x for x in v if match(x, rb)])
        return v if v is not None else {}
    t = find_type(svc, seg, ident is not None)
    b = json.loads(json.dumps(MIN.get(t, {}))) if t else {}
    if b.get('__err'): b = {}
    if ident is None:
        return b if t else {'total': 0, 'totalPages': 0, 'data': []}
    b.update({'id': ident, 'uri': world.U(svc, seg, ident)}); b.setdefault('name', 'x'); return b
def registry_body(path):
    return {'updateType': 'ADDED', 'element': {'path': path, 'type': 'rsi', 'locators': ['rudi-ws://localhost:14713' + path], 'serializationFormats': ['JSON']}}
async def ws_handler(reader, writer):
    head = await reader.readuntil(b'\r\n\r\n')
    key = [l.split(b':', 1)[1].strip() for l in head.split(b'\r\n') if l.lower().startswith(b'sec-websocket-key')][0]
    acc = base64.b64encode(hashlib.sha1(key + b'258EAFA5-E914-47DA-95CA-C5AB0DC85B11').digest())
    writer.write(b'HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: ' + acc + b'\r\n\r\n'); await writer.drain()
    async def send(o):
        d = json.dumps(o).encode(); n = len(d)
        writer.write(b'\x81' + (bytes([n]) if n < 126 else b'\x7e' + struct.pack('>H', n) if n < 65536 else b'\x7f' + struct.pack('>Q', n)) + d); await writer.drain()
    try:
        while True:
            b1, b2 = await reader.readexactly(2); op = b1 & 0x0f; ln = b2 & 0x7f
            if ln == 126: ln = struct.unpack('>H', await reader.readexactly(2))[0]
            elif ln == 127: ln = struct.unpack('>Q', await reader.readexactly(8))[0]
            mask = await reader.readexactly(4) if b2 & 0x80 else b'\0\0\0\0'
            raw = await reader.readexactly(ln); data = bytes(c ^ mask[i % 4] for i, c in enumerate(raw))
            if op == 8: break
            if op not in (1, 2): continue
            msg = json.loads(data); t = msg.get('type'); svc = msg.get('service')
            if t == 'ping': await send({'type': 'pong', 'service': svc, 'requestId': msg.get('requestId'), 'statusCode': 200}); continue
            if t not in ('actionRequest','ping'): LOG.write(json.dumps({'unknown_type': t, 'msg': json.dumps(msg)[:300]}) + '\n')
            if t != 'actionRequest': continue
            cmd = (msg.get('command') or '').lower(); path = msg.get('path') or '/'; rb = msg.get('body')
            if svc and svc != '/registry': SVCS.add(svc)
            LOG.write(json.dumps({'service': svc, 'cmd': cmd, 'path': path, 'body': rb}) + '\n')
            if svc == '/registry' and path in ('/', ''): resp = [registry_body(p) for p in SERVICES]
            elif svc == '/mcppopupmanager' and len([x for x in path.split('/') if x]) == 1: resp = []
            elif svc == '/registry' and path.startswith('/'): resp = registry_body(path)
            elif cmd == 'retrieve': resp = body_for(svc, path, rb)
            else: resp = {'id': 'x', 'uri': 'x', 'name': 'x'}
            LOG.write(json.dumps({'resp': svc + path, 'v': json.dumps(resp)[:140]}) + '\n')
            await send({'type': 'actionResponse', 'service': svc, 'requestId': msg['requestId'], 'statusCode': 200, 'body': resp, 'headers': {}})
            if svc != '/registry' and 'subscribe' not in json.dumps(msg).lower(): await send({'type': 'actionCompleted', 'service': svc, 'requestId': msg['requestId']})
    except (asyncio.IncompleteReadError, ConnectionResetError): pass
    finally: writer.close()
class H(BaseHTTPRequestHandler):
    def _d(self): self.send_response(404); self.send_header('Access-Control-Allow-Origin', '*'); self.send_header('Content-Length', '0'); self.end_headers()
    do_GET = do_POST = do_PUT = _d
    def do_OPTIONS(self):
        self.send_response(204)
        for k in ('Origin', 'Headers', 'Methods'): self.send_header('Access-Control-Allow-' + k, '*')
        self.end_headers()
    def log_message(self, *a): pass
threading.Thread(target=lambda: HTTPServer(('127.0.0.1', 29734), H).serve_forever(), daemon=True).start()
async def main():
    srv = await asyncio.start_server(ws_handler, '127.0.0.1', 14713)
    async with srv: await srv.serve_forever()
asyncio.run(main())
