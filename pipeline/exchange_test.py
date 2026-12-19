"""Loopback-only standalone import probe. Serves five named resources; no file listings."""
from pathlib import Path
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from urllib.parse import urlparse
import shutil
ROOT=Path(__file__).resolve().parents[1]
class ImportCheck(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def do_GET(self):
        name=urlparse(self.path).path.lstrip('/')
        if not name:
            self.send_response(200);self.send_header('Content-Type','text/html');self.end_headers()
            self.wfile.write(b'<!doctype html><title>Importing</title><style>body{margin:0}</style><canvas></canvas><script type=module src="check.js"></script>')
            return
        if name=='favicon.ico':
            self.send_response(204);self.end_headers();return
        files={'check.js':(ROOT/'.work/standalone.js','text/javascript'),'day_1k.hdr':(ROOT/'sources/cc0/day_1k.hdr','application/octet-stream')}
        for item in ['HUST.glb','HUST-Buildings.glb','HUST-Standard.glb']:files[item]=(ROOT/'models'/item,'model/gltf-binary')
        if name not in files:self.send_error(404);return
        path,mime=files[name]
        self.send_response(200);self.send_header('Content-Type',mime);self.send_header('Content-Length',str(path.stat().st_size));self.end_headers()
        with path.open('rb') as fp:shutil.copyfileobj(fp,self.wfile)
ThreadingHTTPServer(('127.0.0.1',18198),ImportCheck).serve_forever()
