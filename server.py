import http.server, json, sys, threading
LOG = sys.argv[1]
class A(http.server.BaseHTTPRequestHandler):
    def log_message(self,*a): pass
    def _go(self):
        code = 307 if self.path.startswith('/api') else 302
        self.send_response(code); self.send_header('Location','http://localhost:18002/register'); self.send_header('Content-Length','0'); self.end_headers()
    do_GET = _go
    def do_POST(self):
        self.rfile.read(int(self.headers.get('Content-Length') or 0)); self._go()
class B(http.server.BaseHTTPRequestHandler):
    def log_message(self,*a): pass
    def _hit(self):
        n = int(self.headers.get('Content-Length') or 0); body = self.rfile.read(n).decode() if n else ''
        rec = {'client': self.headers.get('X-Lab-Client'), 'method': self.command, 'path': self.path, 'host': self.headers.get('Host'),
               'authorization': 'Authorization' in self.headers, 'cookie': 'Cookie' in self.headers, 'x_api_key': 'X-Api-Key' in self.headers, 'body': bool(body)}
        with open(LOG,'a') as f: f.write(json.dumps(rec)+'\n')
        self.send_response(200); self.send_header('Content-Length','2'); self.end_headers(); self.wfile.write(b'ok')
    do_GET = _hit; do_POST = _hit
for port,h in ((18001,A),(18002,B)):
    s = http.server.ThreadingHTTPServer(('127.0.0.1',port),h); threading.Thread(target=s.serve_forever,daemon=True).start()
print('up', flush=True); threading.Event().wait()
