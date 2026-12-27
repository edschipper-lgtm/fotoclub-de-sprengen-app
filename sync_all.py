#!/usr/bin/env python3
"""Gecombineerd synchronisatiescript voor Fotoclub De Sprengen (v1.3)."""
import collections
import datetime
import json
import re
import sys
from pathlib import Path
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

BASE = 'https://www.fotoclubdesprengen.nl'
ROOT_PAGES = {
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

IMAGE_HOSTS = (
    'fotoclubdesprengen.nl',
    'jimdo.com',
    'jimstatic.com',
    'jimcdn.com',
    'jimdo-storage.com',
    'jimcontent.com',
)

def is_allowed_host(host):
    if not host:
        return False
    return any(host == h or host.endswith('.' + h) for h in IMAGE_HOSTS)

def scrape_page(session, url):
    r = session.get(url, timeout=25)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, 'html.parser')
    modules = soup.select('.j-module')
    if modules:
        nodes = modules
    else:
        root = soup.select_one('#content') or soup.select_one('main') or soup.body
        if not root:
            return '', [], [], []
        for unwanted in root.select('header,footer,nav,.jtpl-navigation,.jtpl-footer,script,style'):
            unwanted.decompose()
        nodes = [root]

    title = (soup.title.get_text(' ', strip=True).split(' - ')[0] if soup.title else '').strip()
    texts, images, sub_urls = [], [], []

    for node in nodes:
        for tag in node.find_all(['h1', 'h2', 'h3', 'p', 'li'], recursive=True):
            t = re.sub(r'\s+', ' ', tag.get_text(' ', strip=True)).strip()
            if t and 6 < len(t) < 1600 and t not in texts:
                if not any(v in t.lower() for v in ('cookiebeleid', 'privacyverklaring', 'wettelijke garantie')):
                    texts.append(t)

        for a in node.find_all('a', href=True):
            href = a['href']
            full_href = urljoin(r.url, href)
            parsed = urlparse(full_href)
            if parsed.scheme == 'https' and is_allowed_host(parsed.hostname):
                if re.search(r'\.(?:jpg|jpeg|png|webp)(?:[?#]|$)', parsed.path, re.I):
                    if full_href not in images:
                        images.append(full_href)
                elif parsed.hostname in ('www.fotoclubdesprengen.nl', 'fotoclubdesprengen.nl'):
                    path = parsed.path.rstrip('/') + '/'
                    if any(path.startswith(p) for p in ('/foto-s/maandfoto-s/', '/foto-s/estafette-foto/', '/workshops/', '/foto-s/')):
                        if path != urlparse(url).path.rstrip('/') + '/' and full_href not in sub_urls:
                            sub_urls.append(full_href)

        for img in node.find_all('img'):
            srcset = img.get('data-srcset') or img.get('srcset') or ''
            options = [img.get('data-original'), img.get('data-src'), img.get('data-image'), img.get('src')]
            if srcset:
                options.insert(0, srcset.split(',')[-1].strip().split(' ')[0])
            for x in options:
                if x and not x.startswith('data:'):
                    src = urljoin(r.url, x)
                    parsed = urlparse(src)
                    if parsed.scheme == 'https' and is_allowed_host(parsed.hostname):
                        if src not in images and not any(v in src.lower() for v in ('logo', 'icon', 'favicon', 'sprite')):
                            images.append(src)
                    break

    return title, texts, images, sub_urls

def main():
    out_path = Path(__file__).with_name('site-content.json')
    data = json.loads(out_path.read_text(encoding='utf-8')) if out_path.exists() else {'pages': {}}
    pages = data.setdefault('pages', {})

    session = requests.Session()
    session.headers['User-Agent'] = 'Mozilla/5.0 (compatible; FotoclubDeSprengenSync/3.0)'

    updated = 0
    for key, route in ROOT_PAGES.items():
        try:
            title, blocks, images, sub_urls = scrape_page(session, BASE + route)
            groups = []
            if key in ('maandfoto', 'workshopfoto', 'estafette'):
                seen_subs = set()
                queue = collections.deque(sub_urls[:25])
                while queue:
                    sub_url = queue.popleft()
                    if sub_url in seen_subs:
                        continue
                    seen_subs.add(sub_url)
                    try:
                        sub_title, sub_blocks, sub_images, _ = scrape_page(session, sub_url)
                        if sub_images:
                            groups.append({
                                'title': sub_title or sub_url.rstrip('/').split('/')[-1].replace('-', ' ').title(),
                                'blocks': sub_blocks[:20],
                                'images': sub_images[:120],
                            })
                    except Exception:
                        pass

            if blocks or images or groups:
                entry = {
                    'title': title or key.title(),
                    'blocks': blocks[:80],
                    'images': images[:120],
                    'links': [],
                }
                if groups:
                    entry['groups'] = groups
                prev = pages.get(key) or {}
                if not entry.get('images') and prev.get('images'):
                    entry['images'] = prev['images']
                if not entry.get('groups') and prev.get('groups'):
                    entry['groups'] = prev['groups']
                pages[key] = entry
                updated += 1
                print(f'[OK] {key}: {len(blocks)} regels, {len(images)} fotos, {len(groups)} subgroepen')
        except Exception as ex:
            print(f'[FOUT] {key}: {ex}', file=sys.stderr)

    for name, slug in MEMBERS.items():
        key = f'member:{name}'
        try:
            title, blocks, images, _ = scrape_page(session, f'{BASE}/foto-s/fotopagina-s-leden/{slug}/')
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
