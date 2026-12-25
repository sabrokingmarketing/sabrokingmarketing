"""Local preview with the same clean URLs, redirects and security headers as vercel.json. Run: python3 tools/serve.py [port]"""
import http.server,json,os,re,sys,functools
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PUB=ROOT+'/public'; CFG=json.load(open(ROOT+'/vercel.json'))
rx=lambda s: re.compile('^'+re.sub(r':path\*','(.*)',s)+'$')
RED=[(rx(r['source']),r['destination']) for r in CFG['redirects'] if 'has' not in r]; HEAD=[(rx(h['source']),h['headers']) for h in CFG['headers']]
class H(http.server.SimpleHTTPRequestHandler):
    extensions_map={**http.server.SimpleHTTPRequestHandler.extensions_map,'.webp':'image/webp','.webmanifest':'application/manifest+json','.woff2':'font/woff2','.txt':'text/plain; charset=utf-8','.html':'text/html; charset=utf-8'}
    def log_message(self,*a): pass
    def end_headers(self):
        p=self.path.split('?')[0]; out={}
        for r,hs in HEAD:
            if r.match(p): out.update({h['key']:h['value'] for h in hs})
        for k,v in out.items():
            if k!='Strict-Transport-Security': self.send_header(k,v.replace('; upgrade-insecure-requests',''))   # local preview has no https
        super().end_headers()
    def do_GET(self):
        p=self.path.split('?')[0]
        for r,d in RED:
            if r.match(p): self.send_response(308); self.send_header('Location',d); self.end_headers(); return
        if p!='/' and not os.path.splitext(p)[1]:
            if os.path.isfile(PUB+p+'.html'): self.path=p+'.html'; q=self.path
            else: return self.missing()
        elif p!='/' and not os.path.isfile(PUB+p): return self.missing()
        super().do_GET()
    do_HEAD=do_GET
    def missing(self):
        b=open(PUB+'/404.html','rb').read(); self.send_response(404); self.send_header('Content-Type','text/html; charset=utf-8'); self.send_header('Content-Length',str(len(b))); self.end_headers(); self.wfile.write(b)
def server(port=0): return http.server.ThreadingHTTPServer(('127.0.0.1',port),functools.partial(H,directory=PUB))
if __name__=='__main__':
    s=server(int(sys.argv[1]) if len(sys.argv)>1 else 4000); print('http://127.0.0.1:%d'%s.server_port); s.serve_forever()
