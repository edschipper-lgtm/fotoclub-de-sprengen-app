#!/usr/bin/env python3
"""Gecombineerd synchronisatiescript voor Fotoclub De Sprengen (v2.0)."""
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

def canonical_image_key(url):
    parsed = urlparse(url)
    path = re.sub(r'/\d+x\d+/', '/', parsed.path.lower())
    path = re.sub(r'/s[a-z0-9_-]+/', '/', path).rstrip('/')
    return f'{parsed.hostname.lower()}{path}'

def add_image(images, seen_keys, url):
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
    ckey = canonical_image_key(url)
    if ckey not in seen_keys:
        seen_keys.add(ckey)
        images.append(url)

def extract_year_range(text):
    m = re.search(r'\b(20\d{2}\s*[-–]\s*20\d{2})\b', text)
    return m.group(1).replace(' ', '') if m else None

def is_group_heading(text):
    t = text.strip()
    if not t or len(t) > 140:
        return False
    low = t.lower()
    if any(skip in low for skip in ('klik op de foto', 'tik op de foto', 'cookiebeleid', 'privacyverklaring')):
        return False
    if re.search(r'(maandfoto|estafette|workshop|thema\s*[:\"\x27]|\bserie\s+[a-z0-9]|\b20\d{2}\s*[-–]\s*20\d{2})', low):
        return True
    return False

def extract_module_images(node, base_url):
    imgs, seen_keys = [], set()
    for a in node.find_all('a', href=True):
        full_href = urljoin(base_url, a['href'])
        parsed = urlparse(full_href)
        if parsed.scheme == 'https' and is_allowed_host(parsed.hostname):
            if re.search(r'\.(?:jpg|jpeg|png|webp)(?:[?#]|$)', parsed.path, re.I):
                add_image(imgs, seen_keys, full_href)
    for img in node.find_all('img'):
        for attr in ('data-original', 'data-src', 'data-image', 'data-url', 'src'):
            val = img.get(attr)
            if val:
                add_image(imgs, seen_keys, urljoin(base_url, val))
                break
    for m in IMG_EXT_RE.findall(str(node)):
        add_image(imgs, seen_keys, m)
    return imgs

def scrape_page(session, url, allowed_sub_prefix=None, page_key=None):
    r = session.get(url, timeout=25)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, 'html.parser')

    content_nodes = soup.select('.j-module') or [soup.select_one('#content') or soup.select_one('main') or soup.body]
    title = (soup.title.get_text(' ', strip=True).split(' - ')[0] if soup.title else '').strip()
    texts, seen_text_keys, images, seen_all_keys, sub_urls, groups = [], set(), [], set(), [], []
    current_group = None
    active_year = extract_year_range(title)

    for node in content_nodes:
        if not node:
            continue

        node_texts = []
        for tag in node.find_all(['h1', 'h2', 'h3', 'p', 'li'], recursive=True):
            t = re.sub(r'\s+', ' ', tag.get_text(' ', strip=True)).strip()
            tkey = t.lower()
            if t and 4 < len(t) < 1600 and tkey not in seen_text_keys:
                if not any(v in tkey for v in ('cookiebeleid', 'privacyverklaring', 'wettelijke garantie')):
                    seen_text_keys.add(tkey)
                    node_texts.append(t)
                    texts.append(t)

        for t in node_texts:
            yr = extract_year_range(t)
            if yr:
                active_year = yr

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
        unique_node_images = []
        for im in node_images:
            ck = canonical_image_key(im)
            if ck not in seen_all_keys:
                seen_all_keys.add(ck)
                images.append(im)
                unique_node_images.append(im)

        heading = next((t for t in node_texts if is_group_heading(t)), None)
        if heading:
            h_low = heading.lower()
            if page_key == 'maandfoto' and ('workshop' in h_low or 'estafette' in h_low):
                continue
            if page_key == 'estafette' and ('workshop' in h_low or 'maandfoto' in h_low):
                continue
            if page_key == 'workshopfoto' and ('maandfoto' in h_low or 'estafette' in h_low):
                continue

            final_heading = heading
            if page_key == 'estafette' and re.search(r'\bserie\s+[a-z0-9]\b', h_low) and active_year and active_year not in heading:
                final_heading = f'{active_year} · {heading}'

            if current_group and (current_group['images'] or current_group['blocks']):
                groups.append(current_group)
            current_group = {
                'title': final_heading,
                'blocks': [t for t in node_texts if t != heading],
                'images': list(unique_node_images),
            }
        elif unique_node_images:
            if not current_group:
                current_group = {'title': title or 'Foto’s', 'blocks': list(node_texts), 'images': []}
            else:
                for t in node_texts:
                    if t not in current_group['blocks']:
                        current_group['blocks'].append(t)
            current_group['images'].extend(unique_node_images)

    if current_group and (current_group['images'] or current_group['blocks']):
        groups.append(current_group)

    with_images = [g for g in groups if g['images']]
    if with_images:
        groups = with_images

    # Voor activiteiten: ontdubbel tekstregels extra streng
    if page_key == 'activiteiten':
        texts = list(dict.fromkeys(texts))

    return title, texts, images, sub_urls, groups

def main():
    out_path = Path(__file__).with_name('site-content.json')
    data = json.loads(out_path.read_text(encoding='utf-8')) if out_path.exists() else {'pages': {}}
    pages = data.setdefault('pages', {})

    session = requests.Session()
    session.headers['User-Agent'] = 'Mozilla/5.0 (compatible; FotoclubDeSprengenSync/10.0)'

    updated = 0
    for key, route in ROOT_PAGES.items():
        try:
            prefix = SUB_PREFIX_BY_KEY.get(key)
            title, blocks, images, sub_urls, groups = scrape_page(
                session, BASE + route, allowed_sub_prefix=prefix, page_key=key
            )

            if key in ('maandfoto', 'workshopfoto', 'estafette') and prefix:
                seen_subs = set()
                queue = collections.deque(sub_urls[:30])
                while queue:
                    sub_url = queue.popleft()
                    if sub_url in seen_subs:
                        continue
                    seen_subs.add(sub_url)
                    try:
                        sub_title, sub_blocks, sub_images, _, sub_groups = scrape_page(
                            session, sub_url, allowed_sub_prefix=None, page_key=key
                        )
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
                if groups and key in ('maandfoto', 'workshopfoto', 'estafette'):
                    entry['groups'] = groups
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
