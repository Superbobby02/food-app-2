import os,json,re,hashlib,ipaddress,socket
from pathlib import Path
from urllib.parse import urlsplit,parse_qs
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
import requests
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parent; BASE='https://www.themealdb.com/api/json/v1/1/'
def fetch_json(path,params=None):
 r=requests.get(BASE+path,params=params,timeout=15);r.raise_for_status();return r.json()
def find_recipe(obj):
 if isinstance(obj,list):
  for x in obj:
   v=find_recipe(x)
   if v:return v
 if isinstance(obj,dict):
  types=obj.get('@type',[]);types=[types] if isinstance(types,str) else types
  if any(str(x).split('/')[-1]=='Recipe' for x in types):return obj
  for k in ('@graph','mainEntity'):
   if k in obj:
    v=find_recipe(obj[k])
    if v:return v
 return None
def text(x):
 if isinstance(x,str):return x.strip()
 if isinstance(x,dict):return text(x.get('text') or x.get('name') or x.get('value') or '')
 return str(x or '').strip()
def instructions(x):
 if isinstance(x,list):return sum((instructions(y) for y in x),[])
 if isinstance(x,dict):return instructions(x.get('itemListElement') or x.get('text') or x.get('name') or '')
 return [x.strip()] if isinstance(x,str) and x.strip() else []
def import_recipe(url):
 p=urlsplit(url)
 if p.scheme!='https' or not p.hostname or p.username or p.password or p.port not in (None,443):raise ValueError('Enter a public HTTPS recipe URL.')
 for info in socket.getaddrinfo(p.hostname,443,type=socket.SOCK_STREAM):
  if not ipaddress.ip_address(info[4][0]).is_global:raise ValueError('Private URLs are not allowed.')
 response=requests.get(url,timeout=15,allow_redirects=False,stream=True,headers={'User-Agent':'Mozilla/5.0 PrepPlate/7.0'})
 if 300<=response.status_code<400:raise ValueError('Please paste the final recipe URL.')
 response.raise_for_status()
 if 'text/html' not in response.headers.get('content-type','').lower():raise ValueError('Not an HTML recipe page.')
 data=b''
 for chunk in response.iter_content(16384):
  data+=chunk
  if len(data)>2500000:raise ValueError('Page too large.')
 soup=BeautifulSoup(data,'html.parser');recipe=None
 for tag in soup.select('script[type="application/ld+json"]'):
  try:recipe=find_recipe(json.loads(tag.string or tag.get_text()))
  except (ValueError,TypeError):continue
  if recipe:break
 if not recipe:raise ValueError('No readable structured recipe found.')
 raw=recipe.get('recipeIngredient') or []
 if isinstance(raw,dict):raw=raw.get('itemListElement',[])
 if not isinstance(raw,list):raw=[raw]
 flat=[text(x) for x in raw if text(x)]
 cards=[]
 for g in soup.select('.wprm-recipe-ingredient-group'):
  heading=g.select_one('.wprm-recipe-group-name,.wprm-recipe-ingredient-group-name');section=heading.get_text(' ',strip=True) if heading else 'Ingredients'
  cards.extend((section,x.get_text(' ',strip=True)) for x in g.select('.wprm-recipe-ingredient'))
 def norm(s):return re.sub(r'[^a-z0-9]','',s.lower())
 groups=[];offset=0
 for x in flat:
  section='Ingredients';a=norm(x)
  for j in range(offset,len(cards)):
   name,c=cards[j];b=norm(c)
   if a==b or (len(a)>8 and a in b) or (len(b)>8 and b in a):section=name;offset=j+1;break
  groups.append({'text':x,'section':section})
 image=recipe.get('image') or ''
 if isinstance(image,list):image=image[0] if image else ''
 if isinstance(image,dict):image=image.get('url','')
 yield_=recipe.get('recipeYield',4)
 if isinstance(yield_,list):yield_=yield_[0] if yield_ else 4
 m=re.search(r'\d+',str(yield_));servings=int(m.group()) if m else 4
 n=recipe.get('nutrition') or {};n=n if isinstance(n,dict) else {}
 return {'id':'web-'+hashlib.sha256(url.encode()).hexdigest()[:18],'name':text(recipe.get('name')) or 'Imported Recipe','source':url,'image':str(image),'category':text(recipe.get('recipeCategory')) or 'Imported','servings':max(1,servings),'ingredients':groups,'steps':instructions(recipe.get('recipeInstructions') or []),'nutrition':{k:text(n.get(v)) for k,v in [('calories','calories'),('protein','proteinContent'),('carbs','carbohydrateContent'),('fat','fatContent')]}}
class Handler(SimpleHTTPRequestHandler):
 def __init__(self,*args,**kwargs):super().__init__(*args,directory=str(ROOT),**kwargs)
 def reply(self,data,code=200):
  raw=json.dumps(data).encode();self.send_response(code);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(raw)));self.end_headers();self.wfile.write(raw)
 def do_GET(self):
  u=urlsplit(self.path);p=parse_qs(u.query)
  if u.path=='/health':return self.reply({'ok':True})
  if u.path in ('/api/search','/api/letter'):
   try:
    if u.path.endswith('search'):
     q=p.get('q',[''])[0].strip()[:80];data=fetch_json('search.php',{'s':q}) if q else {'meals':[]}
    else:
     letter=p.get('f',[''])[0].lower()
     if len(letter)!=1 or not letter.isalpha():return self.reply({'error':'Invalid letter'},400)
     data=fetch_json('search.php',{'f':letter})
    return self.reply(data)
   except Exception:return self.reply({'error':'Recipe database temporarily unavailable'},502)
  if u.path not in ('/','/index.html','/app.js','/sw.js','/manifest.json','/icon.svg'):return self.reply({'error':'Not found'},404)
  return super().do_GET()
 def do_POST(self):
  if self.path!='/api/import':return self.reply({'error':'Not found'},404)
  try:
   n=int(self.headers.get('Content-Length',0))
   if not 0<n<=5000:raise ValueError('Invalid request size')
   return self.reply(import_recipe(json.loads(self.rfile.read(n)).get('url','')))
  except Exception as e:return self.reply({'error':str(e)},400)
if __name__=='__main__':ThreadingHTTPServer(('0.0.0.0',int(os.environ.get('PORT','8000'))),Handler).serve_forever()
