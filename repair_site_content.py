import json,re,sys
from pathlib import Path
from urllib.parse import urljoin
import requests
from bs4 import BeautifulSoup
BASE='https://www.fotoclubdesprengen.nl'
MEMBERS={'Babs Boelens':'babs-boelens','Ben van Damme':'ben-van-damme','Martin Dijkslag':'martin-dijkslag','Dick de Groot':'dick-de-groot','Herman Hollak':'herman-hollak','Maria Jutten':'maria-jutten','Henk Leurink':'henk-leurink','Martin Mornout':'martin-mornout','Gerda Rorije':'gerda-rorije','Jannes Rosman':'jannes-rosman','Ed Schipper':'ed-schipper','Gerhard Tibben':'gerhard-tibben','Miranda van Triest':'miranda-van-triest'}
PAGES={'nieuws':'/nieuws/','activiteiten':'/activiteiten-1/','jaarprogramma':'/jaarprogramma/'}
path=Path('site-content.json')
if not path.exists():raise SystemExit('site-content.json ontbreekt: voer eerst sync_website.py uit')
data=json.loads(path.read_text(encoding='utf-8'));pages=data.setdefault('pages',{})
if not isinstance(pages,dict):raise SystemExit('pages moet een object zijn')
session=requests.Session();session.headers['User-Agent']='Mozilla/5.0 (compatible; SprengenApp/1.0)'
def scrape(url):
 r=session.get(url,timeout=30);r.raise_for_status();soup=BeautifulSoup(r.text,'html.parser')
 # Jimdo Creator: j-module contains actual content, no HTML main element is required
 modules=soup.select('.j-module')
 if modules: nodes=modules
 else:
  root=soup.select_one('#content') or soup.select_one('main') or soup.body
  if not root:return [],[]
  for unwanted in root.select('header,footer,nav,.jtpl-navigation,.jtpl-footer,script,style'):unwanted.decompose()
  nodes=[root]
 texts=[];images=[]
 for node in nodes:
  for tag in node.find_all(['h1','h2','h3','p','li'],recursive=True):
   t=tag.get_text(' ',strip=True)
   if t and t not in texts and len(t)<1600 and not any(v in t.lower() for v in ['cookiebeleid','privacyverklaring','wettelijke garantie']):texts.append(t)
  for a in node.find_all('a',href=True):
   href=a['href'];
   if re.search(r'\.(?:jpg|jpeg|png|webp)(?:[?#]|$)',href,re.I):
    src=urljoin(r.url,href)
    if src not in images:images.append(src)
  for img in node.find_all('img'):
   srcset=img.get('data-srcset') or img.get('srcset') or ''
   options=[img.get('data-original'),img.get('data-src'),img.get('src')]
   if srcset:options.insert(0,srcset.split(',')[-1].strip().split(' ')[0])
   for x in options:
    if x and not x.startswith('data:'):
     src=urljoin(r.url,x)
     if src not in images and not any(v in src.lower() for v in ['logo','icon','favicon','sprite']):images.append(src)
     break
 return texts,images
count=0
for key,route in {**PAGES,**{'member:'+name:'/foto-s/fotopagina-s-leden/'+slug+'/' for name,slug in MEMBERS.items()}}.items():
 try:
  blocks,images=scrape(BASE+route)
  if blocks or images:
   pages[key]={'title':key[7:] if key.startswith('member:') else key.title(),'blocks':blocks,'images':images,'links':[]}
   count+=1
  print(key, 'tekstregels:',len(blocks),'fotos:',len(images))
 except Exception as ex:print('FOUT',key,str(ex),file=sys.stderr)
path.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
print('Bijgewerkte pagina’s:',count)
