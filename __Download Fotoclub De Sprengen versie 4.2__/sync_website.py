#!/usr/bin/env python3
"""Sync public Jimdo pages and linked photo subpages into same-origin JSON."""
import requests,json,re,datetime,collections,urllib.parse,sys
from pathlib import Path
from bs4 import BeautifulSoup
BASE='https://www.fotoclubdesprengen.nl'
ROOTS={'home':'/','news':'/nieuws/','events':'/activiteiten-1/','program':'/jaarprogramma/','gallery':'/foto-s/','workshops':'/workshops/','expo':'/expo/','contact':'/contact/','month':'/foto-s/maandfoto-s/','relay':'/foto-s/estafette-foto/','photomembers':'/foto-s/fotopagina-s-leden/'}
P=Path(__file__).with_name('site-content.json');old=json.loads(P.read_text());pages=old['pages'];paths={v:k for k,v in ROOTS.items()};q=collections.deque(ROOTS.items());seen=set();success=0
while q and len(seen)<100:
 key,path=q.popleft()
 if path in seen:continue
 seen.add(path)
 try:
  r=requests.get(BASE+path,timeout=18,headers={'User-Agent':'FotoclubDeSprengenAppSync/1.0'});r.raise_for_status()
  soup=BeautifulSoup(r.text,'html.parser')
  for el in soup.select('script,style,nav,footer,header,form,aside,.jtpl-navigation,.jtpl-footer'):el.decompose()
  area=next((x for sel in ('main','.jtpl-content','#content','body') if (x:=soup.select_one(sel)) and len(x.get_text(' ',strip=True))>50),soup)
  blocks=[];used=set()
  for el in area.find_all(['h1','h2','h3','h4','p','li']):
   t=re.sub(r'\s+',' ',el.get_text(' ',strip=True)).strip()
   if len(t)<7 or len(t)>1300 or t in used:continue
   if any(z in t.lower() for z in ('privacyverklaring','cookiebeleid','alle rechten voorbehouden','wettelijke garantie','beschermde pagina')):continue
   used.add(t);blocks.append(t)
  links=[];linkseen=set()
  for a in area.find_all('a',href=True):
   u=urllib.parse.urlparse(urllib.parse.urljoin(BASE+path,a['href']))
   target=u.path.rstrip('/')+'/'
   if u.hostname not in ('www.fotoclubdesprengen.nl','fotoclubdesprengen.nl'):continue
   if not (target.startswith('/foto-s/') or target.startswith('/workshops/') or target.startswith('/expo/')):continue
   if target==path or target in linkseen or target.startswith('/leden-pagina/'):continue
   linkseen.add(target)
   if target not in paths:
    if len(paths)>=100:continue
    paths[target]='sub_'+str(len(paths))
   label=a.get_text(' ',strip=True) or target.strip('/').split('/')[-1].replace('-',' ').title()
   links.append({'id':paths[target],'label':label[:80]})
   if target not in seen:q.append((paths[target],target))
  images=[]
  for im in area.find_all('img'):
   src=im.get('data-src') or im.get('data-original') or im.get('data-image') or im.get('src') or ((im.get('srcset') or '').split(',')[0].strip().split(' ')[0])
   if not src:continue
   u=urllib.parse.urlparse(urllib.parse.urljoin(BASE+path,src))
   if not u.scheme=='https' or not any(u.hostname==x or u.hostname.endswith('.'+x) for x in ('fotoclubdesprengen.nl','jimdo.com','jimstatic.com','jimcdn.com','jimdo-storage.com','jimcontent.com')):continue
   if u.geturl() not in images:images.append(u.geturl())
  # Additional full-size images linked from gallery thumbnails are collected below.
  for a in area.find_all('a',href=True):
   href=a['href']; uu=urllib.parse.urlparse(urllib.parse.urljoin(BASE+path,href))
   if uu.scheme!='https' or not uu.hostname:continue
   if not any(uu.hostname==x or uu.hostname.endswith('.'+x) for x in ('fotoclubdesprengen.nl','jimdo.com','jimstatic.com','jimcdn.com','jimdo-storage.com','jimcontent.com')):continue
   if re.search(r'\.(jpe?g|png|webp)(\?|$)',uu.path,re.I) and uu.geturl() not in images:images.append(uu.geturl())
  if not blocks and not links and not images:raise ValueError('Geen inhoud')
  title=(soup.title.get_text(' ',strip=True).split(' - ')[0] if soup.title else key)
  pages[key]={'title':title,'blocks':blocks[:70],'links':links[:100],'images':images[:80]}
  success+=1
 except Exception as e:print('Overgeslagen:',path,str(e),file=sys.stderr)
if not success:sys.exit('Geen pagina kon worden bijgewerkt')
old['updated']=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M UTC')
P.write_text(json.dumps(old,ensure_ascii=False,indent=2)+'\n')
print('Bijgewerkt:',success,'pagina’s')
