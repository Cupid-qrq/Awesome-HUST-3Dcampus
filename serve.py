"""Serve the offline campus, bound to this machine. No external networking."""
from pathlib import Path
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import argparse, functools, sys, re, webbrowser, threading
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parent
class CampusRequest(SimpleHTTPRequestHandler):
    extensions_map = {**SimpleHTTPRequestHandler.extensions_map,'.glb':'model/gltf-binary','.js':'text/javascript','.mjs':'text/javascript','.bin':'application/octet-stream','.webp':'image/webp','.mp4':'video/mp4'}
    def translate_path(self,path):
        rel=unquote(urlsplit(path).path)
        if re.fullmatch(r'/output/(?:HUST\.mp4|HUST-Ortho\.jpg|pdf/HUST-(?:Plan|Atlas|Buildings)\.pdf|(?:4K|Dusk)/\d\d_[a-z0-9]+\.png|360/[a-z0-9]+\.jpg)',rel):
            return str(ROOT/rel[1:])
        return super().translate_path(path)
    def end_headers(self):
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Cache-Control','no-cache')
        super().end_headers()
    def log_message(self,fmt,*args):
        if '--verbose' in sys.argv:super().log_message(fmt,*args)
    def list_directory(self,path):
        return self.send_error(404)
    def do_GET(self):
        # Byte ranges keep seeking through the optional film instantaneous.
        if self.headers.get('Range') and self.path.split('?')[0].lower().endswith('.mp4'):
            name=Path(self.translate_path(self.path))
            if name.is_file():
                m=re.fullmatch(r'bytes=(\d+)-(\d*)',self.headers['Range'].strip())
                size=name.stat().st_size
                if m:
                    start=int(m[1]);end=min(size-1,int(m[2] or size-1))
                    if end<start:return self.send_error(416)
                    self.send_response(206)
                    self.send_header('Content-Type','video/mp4')
                    self.send_header('Content-Range',f'bytes {start}-{end}/{size}')
                    self.send_header('Content-Length',str(end-start+1))
                    self.send_header('Accept-Ranges','bytes')
                    self.end_headers()
                    with name.open('rb') as fp:
                        fp.seek(start);n=end-start+1
                        while n:
                            chunk=fp.read(min(1048576,n))
                            if not chunk:break
                            self.wfile.write(chunk);n-=len(chunk)
                    return
        return super().do_GET()
class Server(ThreadingHTTPServer):
    daemon_threads=True
    def handle_error(self,request,client_address):
        if isinstance(sys.exc_info()[1],(ConnectionAbortedError,ConnectionResetError,BrokenPipeError)):return
        super().handle_error(request,client_address)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--port',type=int,default=0)
    parser.add_argument('--no-browser',action='store_true')
    parser.add_argument('--verbose',action='store_true')
    a=parser.parse_args()
    with Server(('127.0.0.1',a.port),functools.partial(CampusRequest,directory=str(ROOT/'viewer'))) as server:
        url='http://127.0.0.1:%s/'%server.server_port
        print('Cupid-华中科技大学三维校园  '+url+'\nCtrl+C 退出',flush=True)
        if not a.no_browser:threading.Timer(.55,lambda:webbrowser.open_new_tab(url)).start()
        try:server.serve_forever()
        except KeyboardInterrupt:pass

if __name__=='__main__':main()
