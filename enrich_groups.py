"""Enrich existing site-content.json with groups from public Jimdo page DOM.
Run after sync_website.py. Only attaches images when clearly inside a group section.
"""
import json,re,sys
from pathlib import Path
from urllib.parse import urljoin
import requests
from bs4 import BeautifulSoup,Tag
ROOT='https://www.fotoclubdesprengen.nl'
SOURCES={'month':ROOT+'/foto-s/maandfoto-s/','relay':ROOT+'/foto-s/estafette-foto/','workshops':ROOT+'/workshops/'}
HEAD=re.compile(r'\b(?:maandfoto(?:\x27s)?\s+)?(januari|februari|maart|april|mei|juni|juli|augustus|september|oktober|november|december)\s*(20\d\d)\b',re.I)
YEAR=re.compile(r'\b(20\d\d)\s*[-–]\s*(20\d\d)\b')
SERIE=re.compile(r'\bserie\s*([A-Z])\b',re.I)
THEME=re.compile(r'\bthema\s*[:\-]?\s*["“]?([^"”\n]+)',re.I)
def text(tag):return ' '.join(tag.stripped_strings).strip()
def image_urls(tag,base):
    urls=[]
    for im in tag.find_all('img'):
        raw=im.get('data-src') or im.get('data-original') or im.get('src')
        if raw and not raw.startswith('data:'):
            u=urljoin(base,raw)
            if u.startswith('https://') and u not in urls:urls.append(u)
    return urls

def groups_for(kind,html,url):
    soup=BeautifulSoup(html,'html.parser')
    root=soup.select_one('main, #content, .jtpl-content, .j-module-wrapper') or soup.body or soup
    # Jimdo modules retain order. Identify section headings in text-only modules,
    # and assign subsequent image modules until the next section heading.
    modules=root.select('.j-module')
    if not modules:
        modules=[x for x in root.find_all(['h1','h2','h3','h4','p','figure','div'],recursive=True) if x.name in ('h1','h2','h3','h4','p','figure')]
    result=[];current=None;season=None;seen=set()
    for mod in modules:
        t=text(mod)
        # Text of photo modules may contain captions; only short text qualifies as heading.
        if len(t)<160:
            if kind=='month':
                m=HEAD.search(t)
                if m:
                    label=f'{m.group(1).capitalize()} {m.group(2)}'
                    if not current or current['title']!=label:
                        current={'title':label,'subtitle':'','images':[]};result.append(current)
                th=THEME.search(t)
                if th and current:
                    current['subtitle']='Thema: '+th.group(1).strip(' .,:')
            elif kind=='relay':
                y=YEAR.search(t)
                if y:season=f'{y.group(1)}-{y.group(2)}';current=None
                sr=SERIE.search(t)
                if sr and season:
                    label=f'{season} · Serie {sr.group(1).upper()}'
                    if not current or current['title']!=label:
                        current={'title':label,'subtitle':'','images':[]};result.append(current)
            elif kind=='workshops':
                if re.search(r'workshop',t,re.I) and not re.fullmatch(r'foto.?s uit workshops',t,re.I):
                    if not current or current['title']!=t:
                        current={'title':t,'subtitle':'','images':[]};result.append(current)
        if current:
            for u in image_urls(mod,url):
                if u not in seen:
                    current['images'].append(u);seen.add(u)
    return result

def main():
    path=Path('site-content.json');data=json.loads(path.read_text(encoding='utf-8'))
    pages=data.get('pages',{})
    for kind,url in SOURCES.items():
        try:
            r=requests.get(url,timeout=35,headers={'User-Agent':'Mozilla/5.0 FotoclubDeSprengenApp/1.0'});r.raise_for_status()
            groups=groups_for(kind,r.text,url)
            key=next((k for k in ([kind]+({'month':['month','monthphotos','maandfoto','maandfotos'],'relay':['relay','estafette'],'workshops':['workshops','workshop']}[kind])) if k in pages),None)
            if key and groups:
                # Don't replace existing content, only add grouped metadata.
                pages[key]['groups']=groups
                print(kind,key,len(groups),'groups',sum(len(g['images']) for g in groups),'images')
            else:print('WARNING: no groups or target page for',kind,file=sys.stderr)
        except Exception as e:print('WARNING:',kind,e,file=sys.stderr)
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
if __name__=='__main__':main()
