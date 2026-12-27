#!/usr/bin/env python3
"""Gecombineerd synchronisatiescript voor Fotoclub De Sprengen (v1.6)."""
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
SUB_PREFIX_BY_KEY = {
    'maandfoto': '/foto-s/maandfoto-s/',
    'estafette': '/foto-s/estafette-foto/',
    'workshopfoto': '/workshops/',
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
IMG_EXT_RE = re.compile(r'https://[^"\'<>\s()]+?\.(?:jpg|jpeg|png|webp)(?:\?[^"\'<>\s()]*)?', re.I)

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

def is_group_heading(text):
    t = text.strip()
    if not t or len(t) > 120:
        return False
    low = t.lower()
    if any(skip in low for skip in ('klik op de foto', 'tik op de foto', 'cookiebeleid', 'privacyverklaring')):
        return False
    if re.search(r'(maandfoto|estafette|workshop|thema\b|\bserie\s+[a-z0-9]|\b20\d{2}\s*[-–]\s*20\d{2}|\b20\d{2}\b)', low):
        return True
    return False

def extract_module_images(node, base_url):
    imgs = []
    for a in node.find_all('a', href=True):
        full_href = urljoin(base_url, a['href'])
        parsed = urlparse(full_href)
        if parsed.scheme == 'https' and is_allowed_host(parsed.hostname):
            if re.search(r'\.(?:jpg|jpeg|png|webp)(?:[?#]|$)', parsed.path, re.I):
                add_image(imgs, full_href)
    for img in node.find_all('img'):
        for attr in ('data-original', 'data-src', 'data-image', 'data-url', 'src'):
            val = img.get(attr)
            if val:
                add_image(imgs, urljoin(base_url, val))
        for attr in ('data-srcset', 'srcset'):
            srcset = img.get(attr) or ''
            if srcset:
                best = srcset.split(',')[-1].strip().split(' ')[0]
                if best:
                    add_image(imgs, urljoin(base_url, best))
    for m in IMG_EXT_RE.findall(str(node)):
        add_image(imgs, m)
    return imgs

def scrape_page(session, url, allowed_sub_prefix=None):
    r = session.get(url, timeout=25)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, 'html.parser')

    content_nodes = soup.select('.j-module') or [soup.select_one('#content') or soup.select_one('main') or soup.body]
    title = (soup.title.get_text(' ', strip=True).split(' - ')[0] if soup.title else '').strip()
    texts, images, sub_urls, groups = [], [], [], []
    current_group = None

    for node in content_nodes:
        if not node:
            continue

        node_texts = []
        for tag in node.find_all(['h1', 'h2', 'h3', 'p', 'li'], recursive=True):
            t = re.sub(r'\s+', ' ', tag.get_text(' ', strip=True)).strip()
            if t and 4 < len(t) < 1600 and t not in node_texts:
                if not any(v in t.lower() for v in ('cookiebeleid', 'privacyverklaring', 'wettelijke garantie')):
                    node_texts.append(t)
                    if t not in texts:
                        texts.append(t)

        # Verzamel sublinks alleen voor het eigen domein-prefix
        if allowed_sub_prefix:
            for a in node.find_all('a', href=True):
                full_href = urljoin(r.url, a['href'])
                parsed = urlparse(full_href)
                if parsed.hostname in ('www.fotoclubdesprengen.nl', 'fotoclubdesprengen.nl'):
                    path = parsed.path.rstrip('/') + '/'
                    cur_path = urlparse(url).path.rstrip('/') + '/'
                    if path.startswith(allowed_sub_prefix) and path != cur_path and full_href not in sub_urls:
                        sub_urls.append(full_href)

        node_images = extract_module_images(node, r.url)
        for im in node_images:
            if im not in images:
                images.append(im)

        # Groepeer per thema/kop in de volgorde van de Jimdo-modules
        heading = next((t for t in node_texts if is_group_heading(t)), None)
        if heading:
            if current_group and (current_group['images'] or current_group['blocks']):
                groups.append(current_group)
            current_group = {'title': heading, 'blocks': [t for t in node_texts if t != heading], 'images': list(node_images)}
        elif node_images:
            if not current_group:
                current_group = {'title': title or 'Foto’s', 'blocks': list(node_texts), 'images': []}
            else:
                for t in node_texts:
                    if t not in current_group['blocks']:
                        current_group['blocks'].append(t)
            for im in node_images:
                if im not in current_group['images']:
                    current_group['images'].append(im)

    if current_group and (current_group['images'] or current_group['blocks']):
        groups.append(current_group)

    # Filter lege kop-groepen zonder foto's als er wel andere groepen met foto's zijn
    with_images = [g for g in groups if g['images']]
    if with_images:
        groups = with_images

    return title, texts, images, sub_urls, groups

def main():
    out_path = Path(__file__).with_name('site-content.json')
    data = json.loads(out_path.read_text(encoding='utf-8')) if out_path.exists() else {'pages': {}}
    pages = data.setdefault('pages', {})

    session = requests.Session()
    session.headers['User-Agent'] = 'Mozilla/5.0 (compatible; FotoclubDeSprengenSync/6.0)'

    updated = 0
    for key, route in ROOT_PAGES.items():
        try:
            prefix = SUB_PREFIX_BY_KEY.get(key)
            title, blocks, images, sub_urls, groups = scrape_page(session, BASE + route, allowed_sub_prefix=prefix)

            if key in ('maandfoto', 'workshopfoto', 'estafette') and prefix:
                seen_subs = set()
                queue = collections.deque(sub_urls[:30])
                while queue:
                    sub_url = queue.popleft()
                    if sub_url in seen_subs:
                        continue
                    seen_subs.add(sub_url)
                    try:
                        sub_title, sub_blocks, sub_images, _, sub_groups = scrape_page(session, sub_url, allowed_sub_prefix=None)
                        if sub_groups:
                            groups.extend(sub_groups)
                        elif sub_images:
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
                print(f'[OK] {key}: {len(blocks)} regels, {len(images)} fotos, {len(groups)} themagroepen')
        except Exception as ex:
            print(f'[FOUT] {key}: {ex}', file=sys.stderr)

    for name, slug in MEMBERS.items():
        key = f'member:{name}'
        try:
            title, blocks, images, _, _ = scrape_page(session, f'{BASE}/foto-s/fotopagina-s-leden/{slug}/')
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
