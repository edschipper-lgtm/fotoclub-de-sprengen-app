#!/usr/bin/env python3
"""Gecombineerd synchronisatiescript voor Fotoclub De Sprengen (v1.5)."""
import collections
import datetime
import html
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

SKIP_IMG_TOKENS = ('logo', 'icon', 'favicon', 'sprite', 'placeholder', 'spinner', 'blank.')
IMG_EXT_RE = re.compile(
    r"""https://[^\s"'<> ()]+?\.(?:jpg|jpeg|png|webp)(?:\?[^\s"'<> ()]*)?""",
    re.I
)

def is_allowed_host(host):
    if not host:
        return False
    return any(host == h or host.endswith('.' + h) for h in IMAGE_HOSTS)

def add_image(images, url):
    if not url:
        return
    url = html.unescape(url).strip()
    if url.startswith('//'):
        url = 'https:' + url
    if url.startswith('data:'):
        return
    parsed = urlparse(url)
    if parsed.scheme != 'https' or not is_allowed_host(parsed.hostname):
        return
    low = url.lower()
    if any(tok in low for tok in SKIP_IMG_TOKENS):
        return
    if url not in images:
        images.append(url)

def scrape_page(session, url):
    r = session.get(url, timeout=25)
    r.raise_for_status()
    raw_html = r.text
    soup = BeautifulSoup(raw_html, 'html.parser')

    # Verwijder navigatie/header/footer om banner- en menu-afbeeldingen te vermijden
    content_nodes = soup.select('.j-module') or [soup.select_one('#content') or soup.select_one('main') or soup.body]
    title = (soup.title.get_text(' ', strip=True).split(' - ')[0] if soup.title else '').strip()
    texts, images, sub_urls = [], [], []

    for node in content_nodes:
        if not node:
            continue
        for tag in node.find_all(['h1', 'h2', 'h3', 'p', 'li'], recursive=True):
            t = re.sub(r'\s+', ' ', tag.get_text(' ', strip=True)).strip()
            if t and 6 < len(t) < 1600 and t not in texts:
                if not any(v in t.lower() for v in ('cookiebeleid', 'privacyverklaring', 'wettelijke garantie')):
                    texts.append(t)

        # 1) Links naar afbeeldingen of relevante subpagina's
        for a in node.find_all('a', href=True):
            full_href = urljoin(r.url, a['href'])
            parsed = urlparse(full_href)
            if parsed.scheme == 'https' and is_allowed_host(parsed.hostname):
                if re.search(r'\.(?:jpg|jpeg|png|webp)(?:[?#]|$)', parsed.path, re.I):
                    add_image(images, full_href)
                elif parsed.hostname in ('www.fotoclubdesprengen.nl', 'fotoclubdesprengen.nl'):
                    path = parsed.path.rstrip('/') + '/'
                    if any(path.startswith(p) for p in ('/foto-s/maandfoto-s/', '/foto-s/estafette-foto/', '/workshops/', '/foto-s/')):
                        if path != urlparse(url).path.rstrip('/') + '/' and full_href not in sub_urls:
                            sub_urls.append(full_href)

        # 2) Gewone <img> tags en lazy-load attributen (ook voor Jimdo galerij-widgets)
        for img in node.find_all('img'):
            for attr in ('data-original', 'data-src', 'data-image', 'data-url', 'src'):
                val = img.get(attr)
                if val:
                    add_image(images, urljoin(r.url, val))
            for attr in ('data-srcset', 'srcset'):
                srcset = img.get(attr) or ''
                if srcset:
                    best = srcset.split(',')[-1].strip().split(' ')[0]
                    if best:
                        add_image(images, urljoin(r.url, best))

        # 3) Fallback: directe Jimdo-CDN image URLs in data-attributen of inline HTML van de module
        node_str = str(node)
        for m in IMG_EXT_RE.findall(node_str):
            add_image(images, m)

    # Extra check: als pagina via sublinks verwijst naar specifieke maandfoto/workshop/estafette in hoofdnavigatie
    if not sub_urls:
        for a in soup.find_all('a', href=True):
            full_href = urljoin(r.url, a['href'])
            parsed = urlparse(full_href)
            if parsed.hostname in ('www.fotoclubdesprengen.nl', 'fotoclubdesprengen.nl'):
                path = parsed.path.rstrip('/') + '/'
                if any(path.startswith(p) for p in ('/foto-s/maandfoto-s/', '/foto-s/estafette-foto/', '/workshops/')):
                    if path != urlparse(url).path.rstrip('/') + '/' and full_href not in sub_urls:
                        sub_urls.append(full_href)

    return title, texts, images, sub_urls

def main():
    out_path = Path(__file__).with_name('site-content.json')
    data = json.loads(out_path.read_text(encoding='utf-8')) if out_path.exists() else {'pages': {}}
    pages = data.setdefault('pages', {})

    session = requests.Session()
    session.headers['User-Agent'] = 'Mozilla/5.0 (compatible; FotoclubDeSprengenSync/5.0)'

    updated = 0
    for key, route in ROOT_PAGES.items():
        try:
            title, blocks, images, sub_urls = scrape_page(session, BASE + route)
            groups = []
            if key in ('maandfoto', 'workshopfoto', 'estafette'):
                seen_subs = set()
                queue = collections.deque(sub_urls[:30])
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
