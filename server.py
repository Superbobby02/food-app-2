import os,json,urllib.request,urllib.parse
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
os.chdir(os.path.dirname(__file__))
class Handler(SimpleHTTPRequestHandler):
 def do_GET(self):
  p=urllib.parse.urlparse(self.path)
  if p.path=='/health':
   data=b'{"ok":true}';self.send_response(200);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data);return
  if p.path=='/api/search':
   q=urllib.parse.parse_qs(p.query).get('q',[''])[0][:80]
   url='https://www.themealdb.com/api/json/v1/1/search.php?s='+urllib.parse.quote(q)
   try:
    with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'PrepPlate/8'}),timeout=12) as r:data=r.read(2000000)
    self.send_response(200)
   except Exception as e:data=json.dumps({'meals':[],'error':'Recipe service unavailable'}).encode();self.send_response(502)
   self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data);return
  if p.path=='/share-target':self.send_response(302);self.send_header('Location','/');self.end_headers();return
  return super().do_GET()
 def do_POST(self):
  self.send_error(400,'Share requests require an installed PWA service worker')
ThreadingHTTPServer(('0.0.0.0',int(os.environ.get('PORT','8000'))),Handler).serve_forever()
