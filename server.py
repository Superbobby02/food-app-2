import os,json,urllib.request,urllib.parse,urllib.error,base64,ipaddress,socket
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from html.parser import HTMLParser
os.chdir(os.path.dirname(__file__))
class RecipeParser(HTMLParser):
 def __init__(self):super().__init__();self.inside=False;self.buf='';self.recipes=[]
 def handle_starttag(self,tag,attrs):
  if tag=='script' and dict(attrs).get('type','').lower()=='application/ld+json':self.inside=True;self.buf=''
 def handle_data(self,data):
  if self.inside:self.buf+=data
 def handle_endtag(self,tag):
  if tag=='script' and self.inside:
   self.inside=False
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

def import_recipe(url):
 u=urllib.parse.urlsplit(url)
 if u.scheme!='https' or not u.hostname:raise ValueError('Enter an HTTPS recipe URL')
 for item in socket.getaddrinfo(u.hostname,443,type=socket.SOCK_STREAM):
  if not ipaddress.ip_address(item[4][0]).is_global:raise ValueError('Private hosts are blocked')
 class NoRedirect(urllib.request.HTTPRedirectHandler):
  def redirect_request(self,*args):raise ValueError('Recipe site redirected; import unavailable')
 with urllib.request.build_opener(NoRedirect()).open(urllib.request.Request(url,headers={'User-Agent':'PrepPlate/11'}),timeout=12) as response:
  if 'text/html' not in response.headers.get('Content-Type',''):raise ValueError('Not an HTML page')
  html=response.read(1200000).decode('utf-8','replace')
 p=RecipeParser();p.feed(html)
 if not p.recipes:raise ValueError('No structured recipe found')
 r=p.recipes[0];steps=r.get('recipeInstructions',[])
 if isinstance(steps,str):steps=[x for x in steps.split('\n') if x.strip()]
 if isinstance(steps,list):steps=[x.get('text','') if isinstance(x,dict) else str(x) for x in steps]
 return {'name':str(r.get('name','Imported recipe')),'servings':str(r.get('recipeYield','4')),'ingredients':r.get('recipeIngredient',[]),'steps':steps,'url':url}
class Handler(SimpleHTTPRequestHandler):
 def json(self,status,obj):
  data=json.dumps(obj).encode();self.send_response(status);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
 def do_GET(self):
  u=urllib.parse.urlsplit(self.path);p=urllib.parse.parse_qs(u.query)
  if u.path=='/health':return self.json(200,{'ok':True})
  if u.path in ('/api/search','/api/letter'):
   arg=('s='+urllib.parse.quote(p.get('q',[''])[0][:80])) if u.path.endswith('search') else ('f='+urllib.parse.quote(p.get('f',['a'])[0][:1]))
   try:
    with urllib.request.urlopen('https://www.themealdb.com/api/json/v1/1/search.php?'+arg,timeout=12) as r:data=json.load(r)
    return self.json(200,data)
   except Exception:return self.json(502,{'error':'Recipe database unavailable','meals':[]})
  if u.path=='/api/import':
   try:return self.json(200,{'recipe':import_recipe(p.get('url',[''])[0][:1500])})
   except Exception as e:return self.json(422,{'error':str(e)[:180]})
  if u.path=='/share-target':self.send_response(302);self.send_header('Location','/');self.end_headers();return
  return super().do_GET()
 def do_POST(self):
  if self.path!='/api/analyze-video':return self.json(404,{'error':'Unknown endpoint'})
  key=os.environ.get('GEMINI_API_KEY','')
  if not key:return self.json(503,{'error':'Gemini is not connected yet. Set GEMINI_API_KEY in Render Environment, then redeploy.'})
  try:
   size=int(self.headers.get('Content-Length','0'));mime=self.headers.get('Content-Type','').split(';')[0]
   if not 100<=size<=14*1048576 or mime not in ('video/mp4','video/webm','video/quicktime'):return self.json(400,{'error':'Use MP4, WebM or MOV under 14 MB.'})
   data=self.rfile.read(size)
   prompt='Extract the cooking recipe from this video including spoken audio and visible text. Return JSON object with name string, servings integer, ingredients array of objects with name, qty number, unit string, section string, steps array of strings, uncertainties array of strings. Do not invent unknown quantities. Explain uncertainties. If not a recipe return empty ingredients.'
   payload={'contents':[{'parts':[{'text':prompt},{'inline_data':{'mime_type':mime,'data':base64.b64encode(data).decode()}}]}],'generationConfig':{'responseMimeType':'application/json'}}
   model=os.environ.get('GEMINI_MODEL','gemini-3.5-flash-lite')
   url='https://generativelanguage.googleapis.com/v1beta/models/'+urllib.parse.quote(model,safe='')+':generateContent'
   request=urllib.request.Request(url,data=json.dumps(payload).encode(),headers={'Content-Type':'application/json','x-goog-api-key':key},method='POST')
   with urllib.request.urlopen(request,timeout=115) as response:result=json.load(response)
   text=''.join(part.get('text','') for c in result.get('candidates',[]) for part in c.get('content',{}).get('parts',[]))
   recipe=json.loads(text)
   if not isinstance(recipe,dict):raise ValueError('Invalid AI response')
   return self.json(200,{'recipe':recipe})
  except urllib.error.HTTPError as e:return self.json(502,{'error':'Gemini rejected request: HTTP '+str(e.code)+'. Check API key, model access and quota.'})
  except Exception as e:return self.json(502,{'error':'Video analysis failed: '+str(e)[:150]})
ThreadingHTTPServer(('0.0.0.0',int(os.environ.get('PORT','8000'))),Handler).serve_forever()
