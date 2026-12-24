import json,re,sys
from pathlib import Path
from urllib.parse import urljoin
import requests
from bs4 import BeautifulSoup
BASE='https://www.fotoclubdesprengen.nl/foto-s/fotopagina-s-leden/'
MEMBERS={'Babs Boelens':'babs-boelens','Ben van Damme':'ben-van-damme','Martin Dijkslag':'martin-dijkslag','Dick de Groot':'dick-de-groot','Herman Hollak':'herman-hollak','Maria Jutten':'maria-jutten','Henk Leurink':'henk-leurink','Martin Mornout':'martin-mornout','Gerda Rorije':'gerda-rorije','Jannes Rosman':'jannes-rosman','Ed Schipper':'ed-schipper','Gerhard Tibben':'gerhard-tibben','Miranda van Triest':'miranda-van-triest'}
path=Path('site-content.json')
if not path.exists():raise SystemExit('site-content.json ontbreekt: voer eerst sync_website.py uit')
data=json.loads(path.read_text(encoding='utf-8'));pages=data.setdefault('pages',{})
session=requests.Session();session.headers['User-Agent']='Mozilla/5.0 (compatible; FotoclubSprengenSync/1.0)'
updated=0
for name,slug in MEMBERS.items():
 key='member:'+name
 try:
  r=session.get(BASE+slug+'/',timeout=25);r.raise_for_status()
  soup=BeautifulSoup(r.text,'html.parser')
  main=soup.select_one('main') or soup.select_one('#content') or soup.select_one('.j-module') or soup.body
  if not main:continue
  blocks=[]
  for tag in main.find_all(['p','h2','h3'],recursive=True):
   t=tag.get_text(' ',strip=True)
   if t and t not in blocks and len(t)<1200 and not any(x in t.lower() for x in ['cookiebeleid','privacyverklaring','wettelijke garantie']):blocks.append(t)
  images=[]
  for img in main.find_all('img'):
   candidates=[img.get('data-src'),img.get('data-original'),img.get('src')]
   srcset=img.get('data-srcset') or img.get('srcset')
   if srcset:candidates.insert(0,srcset.split(',')[-1].strip().split(' ')[0])
   src=next((urljoin(r.url,x) for x in candidates if x and not x.startswith('data:')),None)
   if src and src not in images and not any(t in src.lower() for t in ['logo','icon','favicon']):images.append(src)
  if images or blocks:
   pages[key]={'title':name,'blocks':blocks,'images':images,'links':[]}
   updated+=1
  print(name, 'tekstregels:',len(blocks),'fotos:',len(images))
 except requests.RequestException as ex:print('Ophalen mislukt:',name,str(ex),file=sys.stderr)
path.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
print('Bijgewerkte leden:',updated)
