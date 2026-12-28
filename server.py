import os,json,urllib.request,urllib.parse,ipaddress,socket,re,html,base64
from html.parser import HTMLParser
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
os.chdir(os.path.dirname(__file__))
class RecipeParser(HTMLParser):
 def __init__(self):super().__init__();self.in_script=False;self.buf='';self.recipes=[]
 def handle_starttag(self,tag,attrs):
  a=dict(attrs);self.in_script=tag=='script' and a.get('type','').lower()=='application/ld+json';self.buf='' if self.in_script else self.buf
 def handle_data(self,data):
  if self.in_script:self.buf+=data
 def handle_endtag(self,tag):
  if tag=='script' and self.in_script:
   try:
    data=json.loads(self.buf)
    def walk(v):
     if isinstance(v,list):
      for x in v:yield from walk(x)
     elif isinstance(v,dict):
      t=v.get('@type',[])
      if 'Recipe' in ([t] if isinstance(t,str) else t):yield v
      for x in v.values():yield from walk(x)
    self.recipes.extend(walk(data))
   except (ValueError,TypeError):pass
   self.in_script=False

def safe_recipe(url):
 u=urllib.parse.urlsplit(url)
 if u.scheme!='https' or not u.hostname:raise ValueError('Use an HTTPS recipe URL')
 host=u.hostname.lower()
 if host in ('localhost',) or host.endswith(('.local','.internal')):raise ValueError('Unsupported host')
 for item in socket.getaddrinfo(host,443,type=socket.SOCK_STREAM):
  addr=ipaddress.ip_address(item[4][0]);
  if not addr.is_global:raise ValueError('Private hosts are blocked')
 class NoRedirect(urllib.request.HTTPRedirectHandler):
  def redirect_request(self,req,fp,code,msg,headers,newurl):raise ValueError('Redirect not allowed')
 req=urllib.request.Request(url,headers={'User-Agent':'PrepPlateRecipeReader/9'})
 with urllib.request.build_opener(NoRedirect()).open(req,timeout=12) as response:
  if 'text/html' not in response.headers.get('Content-Type',''):raise ValueError('Not an HTML page')
  page=response.read(1200000).decode('utf-8','replace')
 parser=RecipeParser();parser.feed(page)
 if not parser.recipes:raise ValueError('No structured recipe found on this page')
 r=parser.recipes[0]
 def steps(v):
  if isinstance(v,str):return [x.strip() for x in v.split('\n') if x.strip()]
  if isinstance(v,list):return [x.get('text','') if isinstance(x,dict) else str(x) for x in v]
  return []
 return {'name':str(r.get('name','Imported recipe'))[:160],'ingredients':[str(x) for x in r.get('recipeIngredient',[])][:120], 'steps':steps(r.get('recipeInstructions',[]))[:100], 'url':url,'servings':str(r.get('recipeYield','4'))[:50]}

class Handler(SimpleHTTPRequestHandler):
 def do_GET(self):
  p=urllib.parse.urlparse(self.path)
  if p.path=='/health':
   data=b'{"ok":true}';self.send_response(200);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data);return
  if p.path=='/api/import':
   url=urllib.parse.parse_qs(p.query).get('url',[''])[0][:1500]
   try: payload={'recipe':safe_recipe(url)};status=200
   except Exception as e:payload={'error':str(e)};status=422
   data=json.dumps(payload).encode();self.send_response(status);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data);return
  if p.path=='/api/letter':
   f=urllib.parse.parse_qs(p.query).get('f',[''])[0][:1].lower()
   if not f.isalpha():self.send_error(400);return
   url='https://www.themealdb.com/api/json/v1/1/search.php?f='+f
   try:
    with urllib.request.urlopen(url,timeout=12) as r:data=r.read(2000000)
    self.send_response(200)
   except Exception:data=b'{"meals":[]}';self.send_response(502)
   self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data);return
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
  if urllib.parse.urlsplit(self.path).path!='/api/analyze-video':
   self.send_error(400,'Unsupported POST');return
  def reply(code,payload):
   data=json.dumps(payload).encode();self.send_response(code);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
  key=os.environ.get('GEMINI_API_KEY','')
  if not key:return reply(503,{'error':'Set GEMINI_API_KEY in Render environment settings to enable video analysis. No video was sent.'})
  try:
   length=int(self.headers.get('Content-Length','0'))
   mime=self.headers.get('Content-Type','').split(';')[0]
   if length<100 or length>14*1024*1024 or mime not in ('video/mp4','video/webm','video/quicktime'):
    return reply(400,{'error':'Choose an MP4, WebM or MOV video smaller than 14 MB.'})
   video=self.rfile.read(length)
   prompt='Extract the recipe from the cooking video, including visible text and spoken audio. Return JSON with name (string), servings (integer), ingredients (array of objects with name, qty numeric, unit, section), steps (array of strings), uncertainties (array of strings). Never invent missing amounts; explain uncertainty. Preserve ingredient sections. If no recipe is shown, return an empty ingredients array.'
   payload={'contents':[{'parts':[{'text':prompt},{'inline_data':{'mime_type':mime,'data':base64.b64encode(video).decode()}}]}],'generationConfig':{'responseMimeType':'application/json'}}
   model=os.environ.get('GEMINI_MODEL','gemini-3.5-flash-lite')
   url='https://generativelanguage.googleapis.com/v1beta/models/'+urllib.parse.quote(model,safe='')+':generateContent'
   req=urllib.request.Request(url,data=json.dumps(payload).encode(),headers={'Content-Type':'application/json','x-goog-api-key':key},method='POST')
   with urllib.request.urlopen(req,timeout=115) as resp:result=json.load(resp)
   text=''.join(p.get('text','') for c in result.get('candidates',[]) for p in c.get('content',{}).get('parts',[]))
   recipe=json.loads(text)
   if not isinstance(recipe,dict):raise ValueError('AI returned an invalid recipe')
   return reply(200,{'recipe':recipe})
  except urllib.error.HTTPError as e:
   return reply(502,{'error':'Gemini API rejected the request ('+str(e.code)+'). Check the key, model access, and quota.'})
  except Exception as e:
   return reply(502,{'error':'Analysis failed: '+str(e)[:180]})
ThreadingHTTPServer(('0.0.0.0',int(os.environ.get('PORT','8000'))),Handler).serve_forever()
