import os,json,re,hashlib,ipaddress,socket
from pathlib import Path
from urllib.parse import urlsplit,parse_qs
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
import requests
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parent
BASE='https://www.themealdb.com/api/json/v1/1/'
def get_json(url,params=None):
 r=requests.get(url,params=params,timeout=15);r.raise_for_status();return r.json()
def public_url(url):
 u=urlsplit(url)
 if u.scheme!='https' or not u.hostname or u.username or u.password or u.port not in (None,443):raise ValueError('Enter a public HTTPS recipe URL.')
 for info in socket.getaddrinfo(u.hostname,443,type=socket.SOCK_STREAM):
  if not ipaddress.ip_address(info[4][0]).is_global:raise ValueError('Private URLs are not allowed.')
 return url
def find_recipe(obj):
 if isinstance(obj,list):
  for x in obj:
   r=find_recipe(x)
   if r:return r
 if isinstance(obj,dict):
  types=obj.get('@type',[]);types=[types] if isinstance(types,str) else types
  if any(str(t).split('/')[-1]=='Recipe' for t in types):return obj
  for k in ('@graph','mainEntity','itemListElement'):
   if k in obj:
    r=find_recipe(obj[k])
    if r:return r
 return None
def txt(x):
 if isinstance(x,str):return x.strip()
 if isinstance(x,dict):return txt(x.get('text') or x.get('name') or x.get('value') or '')
 return str(x or '').strip()
def norm(s):return re.sub(r'[^a-z0-9]','',s.lower())
def groups(soup,flat):
 found=[]
 for el in soup.select('.wprm-recipe-ingredient-group'):
  heading=el.select_one('.wprm-recipe-group-name,.wprm-recipe-ingredient-group-name')
  title=heading.get_text(' ',strip=True) if heading else 'Ingredients'
  for li in el.select('.wprm-recipe-ingredient'):
   found.append((title,li.get_text(' ',strip=True)))
 if not found:
  for el in soup.select('.tasty-recipes-ingredients-body'):
   title='Ingredients'
   for node in el.find_all(['h3','h4','li']):
    if node.name in ('h3','h4'):title=node.get_text(' ',strip=True)
    elif node.name=='li':found.append((title,node.get_text(' ',strip=True)))
 out=[];offset=0
 for original in flat:
  section='Ingredients';a=norm(original)
  for j in range(offset,len(found)):
   title,display=found[j];b=norm(display)
   if a==b or (len(a)>8 and a in b) or (len(b)>8 and b in a):section=title;offset=j+1;break
  out.append({'text':original,'section':section})
 return out
def instructions(v):
 if isinstance(v,list):return sum((instructions(x) for x in v),[])
 if isinstance(v,dict):return instructions(v.get('itemListElement') or v.get('text') or v.get('name') or '')
 return [v.strip()] if isinstance(v,str) and v.strip() else []
def import_recipe(url):
 public_url(url)
 r=requests.get(url,timeout=15,allow_redirects=False,headers={'User-Agent':'Mozilla/5.0 (compatible; PrepPlatePersonal/4.0)'},stream=True)
 if 300<=r.status_code<400:raise ValueError('Paste the final recipe URL rather than a redirect.')
 r.raise_for_status()
 if 'text/html' not in r.headers.get('content-type','').lower():raise ValueError('Not an HTML recipe page.')
 data=b''
 for chunk in r.iter_content(16384):
  data+=chunk
  if len(data)>2500000:raise ValueError('Page too large.')
 soup=BeautifulSoup(data,'html.parser');recipe=None
 for tag in soup.select('script[type="application/ld+json"]'):
  try:recipe=find_recipe(json.loads(tag.string or tag.get_text()))
  except (ValueError,TypeError):continue
  if recipe:break
 if not recipe:raise ValueError('This website did not provide a readable recipe card.')
 raw=recipe.get('recipeIngredient') or []
 if isinstance(raw,dict):raw=raw.get('itemListElement',[])
 if not isinstance(raw,list):raw=[raw]
 ingredients=[txt(x) for x in raw if txt(x)]
 image=recipe.get('image') or ''
 if isinstance(image,list):image=image[0] if image else ''
 if isinstance(image,dict):image=image.get('url','')
 yield_text=recipe.get('recipeYield',4)
 if isinstance(yield_text,list):yield_text=yield_text[0] if yield_text else 4
 m=re.search(r'\d+',str(yield_text));servings=int(m.group()) if m else 4
 n=recipe.get('nutrition') or {};n=n if isinstance(n,dict) else {}
 return {'id':'web-'+hashlib.sha256(url.encode()).hexdigest()[:18],'name':txt(recipe.get('name')) or 'Imported recipe','source':url,'image':str(image),'category':txt(recipe.get('recipeCategory')) or 'Imported','servings':max(1,servings),'ingredients':groups(soup,ingredients),'steps':instructions(recipe.get('recipeInstructions') or []),'nutrition':{k:txt(n.get(field)) for k,field in [('calories','calories'),('protein','proteinContent'),('carbs','carbohydrateContent'),('fat','fatContent')]}}
class Handler(SimpleHTTPRequestHandler):
 def __init__(self,*args,**kwargs):super().__init__(*args,directory=str(ROOT),**kwargs)
 def reply(self,obj,code=200):
  b=json.dumps(obj).encode();self.send_response(code);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
 def do_GET(self):
  u=urlsplit(self.path)
  if u.path=='/health':return self.reply({'ok':True})
  if u.path=='/api/search':
   q=parse_qs(u.query).get('q',[''])[0].strip()[:80]
   try:return self.reply(get_json(BASE+'search.php',{'s':q}) if q else {'meals':[]})
   except Exception:return self.reply({'error':'Recipe search temporarily unavailable'},502)
  if u.path=='/api/random':
   try:return self.reply(get_json(BASE+'random.php'))
   except Exception:return self.reply({'error':'Recipe suggestions temporarily unavailable'},502)
  if u.path not in ('/','/index.html','/app.js','/sw.js','/manifest.json','/icon.svg'):return self.reply({'error':'Not found'},404)
  return super().do_GET()
 def do_POST(self):
  if self.path!='/api/import':return self.reply({'error':'Not found'},404)
  try:
   n=int(self.headers.get('Content-Length',0))
   if n<1 or n>5000:raise ValueError('Invalid request')
   url=json.loads(self.rfile.read(n)).get('url','')
   return self.reply(import_recipe(url))
  except Exception as e:return self.reply({'error':str(e)},400)
if __name__=='__main__':ThreadingHTTPServer(('0.0.0.0',int(os.environ.get('PORT','8000'))),Handler).serve_forever()
