"""Alternative local-only runner for the same demo service (no Django required)."""
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from core.service import ROOT,api
import json,os
class Handler(SimpleHTTPRequestHandler):
    def __init__(self,*args,**kwargs):super().__init__(*args,directory=str(ROOT/'web'),**kwargs)
    def do_GET(self):
        if self.path.startswith('/api/'):self.call_api('GET')
        else:super().do_GET()
    def do_POST(self):self.call_api('POST')
    def call_api(self,method):
        try:
            if method=='POST' and self.headers.get('Origin') not in ('http://127.0.0.1:8000','http://localhost:8000',None):raise ValueError('Invalid origin')
            size=int(self.headers.get('Content-Length','0'))
            if size>16384:raise ValueError('Request too large')
            data=api(self.path,method,json.loads(self.rfile.read(size)) if method=='POST' else None);status=200
        except LookupError:data={'error':'Not found'};status=404
        except (ValueError,KeyError,TypeError) as e:data={'error':str(e)};status=400
        body=json.dumps(data,ensure_ascii=False).encode();self.send_response(status);self.send_header('Content-Type','application/json');self.send_header('Cache-Control','no-store');self.end_headers();self.wfile.write(body)
if __name__=='__main__':
    print('Local demo: http://127.0.0.1:8000',flush=True);ThreadingHTTPServer(('127.0.0.1',8000),Handler).serve_forever()
