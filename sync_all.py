#!/usr/bin/env python3
"""Gecombineerd synchronisatiescript voor Fotoclub De Sprengen."""
import datetime
import json
import re
import sys
from pathlib import Path
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

BASE = 'https://www.fotoclubdesprengen.nl'
PAGES = {
    'home': '/',
    'nieuws': '/nieuws/',
    'activiteiten': '/activiteiten-1/',
    'jaarprogramma': '/jaarprogramma/',
    'fotos': '/foto-s/',
    'workshopfoto': '/workshops/',
    'expo': '/expo/',
    'contact': '/contact/',
    'maandfoto': '/foto-s/maandfoto-s/',
    'estafette': '/foto-s/estafette-foto/',
    'ledenfotos': '/foto-s/fotopagina-s-leden/',
}
MEMBERS = {
    'Babs Boelens': 'babs-boelens',
    'Ben van Damme': 'ben-van-damme',
    'Martin Dijkslag': 'martin-dijkslag',
    'Dick de Groot': 'dick-de-groot',
    'Herman Hollak': 'herman-hollak',
    'Maria Jutten': 'maria-jutten',
    'Henk Leurink': 'henk-leurink',
    'Martin Mornout': 'martin-mornout',
    'Gerda Rorije': 'gerda-rorije',
    'Jannes Rosman': 'jannes-rosman',
    'Ed Schipper': 'ed-schipper',
    'Gerhard Tibben': 'gerhard-tibben',
    'Miranda van Triest': 'miranda-van-triest',
}

def scrape(session, url):
    r = session.get(url, timeout=25)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, 'html.parser')
    modules = soup.select('.j-module')
    if modules:
        nodes = modules
    else:
        root = soup.select_one('#content') or soup.select_one('main') or soup.body
        if not root:
            return [], []
        for unwanted in root.select('header,footer,nav,.jtpl-navigation,.jtpl-footer,script,style'):
            unwanted.decompose()
        nodes = [root]

    texts, images = [], []
    for node in nodes:
        for tag in node.find_all(['h1', 'h2', 'h3', 'p', 'li'], recursive=True):
            t = re.sub(r'\s+', ' ', tag.get_text(' ', strip=True)).strip()
            if t and 6 < len(t) < 1600 and t not in texts:
                if not any(v in t.lower() for v in ('cookiebeleid', 'privacyverklaring', 'wettelijke garantie')):
                    texts.append(t)
        for a in node.find_all('a', href=True):
            href = a['href']
            if re.search(r'\.(?:jpg|jpeg|png|webp)(?:[?#]|$)', href, re.I):
                src = urljoin(r.url, href)
                if src not in images:
                    images.append(src)
        for img in node.find_all('img'):
            srcset = img.get('data-srcset') or img.get('srcset') or ''
            options = [img.get('data-original'), img.get('data-src'), img.get('src')]
            if srcset:
                options.insert(0, srcset.split(',')[-1].strip().split(' ')[0])
            for x in options:
                if x and not x.startswith('data:'):
                    src = urljoin(r.url, x)
                    if src not in images and not any(v in src.lower() for v in ('logo', 'icon', 'favicon', 'sprite')):
                        images.append(src)
                    break
    return texts, images

def main():
    out_path = Path(__file__).with_name('site-content.json')
    data = json.loads(out_path.read_text(encoding='utf-8')) if out_path.exists() else {'pages': {}}
    pages = data.setdefault('pages', {})

    session = requests.Session()
    session.headers['User-Agent'] = 'Mozilla/5.0 (compatible; FotoclubDeSprengenSync/2.0)'

    updated = 0
    for key, route in PAGES.items():
        try:
            blocks, images = scrape(session, BASE + route)
            if blocks or images:
                pages[key] = {'title': key.title(), 'blocks': blocks[:80], 'images': images[:80], 'links': []}
                updated += 1
                print(f'[OK] {key}: {len(blocks)} regels, {len(images)} fotos')
        except Exception as ex:
            print(f'[FOUT] {key}: {ex}', file=sys.stderr)

    for name, slug in MEMBERS.items():
        key = f'member:{name}'
        try:
            blocks, images = scrape(session, f'{BASE}/foto-s/fotopagina-s-leden/{slug}/')
            if blocks or images:
                pages[key] = {'title': name, 'blocks': blocks, 'images': images, 'links': []}
                updated += 1
                print(f'[OK] {name}: {len(blocks)} regels, {len(images)} fotos')
        except Exception as ex:
            print(f'[FOUT] {name}: {ex}', file=sys.stderr)

    data['updated'] = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M UTC')
    out_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'Klaar! {updated} pagina’s bijgewerkt in {out_path.name}.')

if __name__ == '__main__':
    main()
