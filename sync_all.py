#!/usr/bin/env python3
"""Gecombineerd synchronisatiescript voor Fotoclub De Sprengen (v2.1)."""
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
FIRST_THREE_KEYS = ('home', 'nieuws', 'activiteiten')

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

SKIP_IMG_TOKENS = (
    'logo', 'icon', 'favicon', 'sprite', 'placeholder', 'spinner', 'blank.',
    'header', 'footer', 'banner', 'avatar', 'badge', 'button', 'social',
    'facebook', 'instagram', 'youtube', 'twitter', 'linkedin',
)
IMG_EXT_RE = re.compile(r'https://[^"'<>\s()]+?\.(?:jpg|jpeg|png|webp)(?:\?[^"'<>\s()]*)?', re.I)


def is_allowed_host(host):
    if not host:
        return False
    return any(host == h or host.endswith('.' + h) for h in IMAGE_HOSTS)


def canonical_image_key(url):
    parsed = urlparse(url)
    path = re.sub(r'/\d+x\d+/', '/', parsed.path.lower())
    path = re.sub(r'/s[a-z0-9_-]+(?=/|$)', '/', path)
    path = re.sub(r'-(?:sm|md|lg|thumb|small|medium|large)(?=\.(?:jpg|jpeg|png|webp)$)', '', path)
    path = re.sub(r'/+', '/', path).rstrip('/')
    return f'{parsed.hostname.lower()}{path}'


def _has_logo_hint(node):
    if node is None:
        return False
    attrs_blob = ' '.join([
        str(node.get('alt') or ''),
        str(node.get('title') or ''),
        str(node.get('aria-label') or ''),
        ' '.join(node.get('class') or []) if isinstance(node.get('class'), list) else str(node.get('class') or ''),
        str(node.get('id') or ''),
    ]).lower()
    if any(tok in attrs_blob for tok in ('logo', 'icon', 'favicon', 'sprite', 'sponsor', 'header', 'footer', 'nav')):
        return True
    try:
        w = int(re.sub(r'\D', '', str(node.get('width') or ''))) if node.get('width') else 0
        h = int(re.sub(r'\D', '', str(node.get('height') or ''))) if node.get('height') else 0
        if (w and w <= 96) or (h and h <= 96):
            return True
    except ValueError:
        pass
    return False


def add_image(images, seen_keys, url, extra_skip_keys=None):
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
    if extra_skip_keys and ckey in extra_skip_keys:
        return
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


def extract_module_images(node, base_url, extra_skip_keys=None):
    imgs, seen_keys = [], set()
    for a in node.find_all('a', href=True):
        if _has_logo_hint(a):
            continue
        full_href = urljoin(base_url, a['href'])
        parsed = urlparse(full_href)
        if parsed.scheme == 'https' and is_allowed_host(parsed.hostname):
            if re.search(r'\.(?:jpg|jpeg|png|webp)(?:[?#]|$)', parsed.path, re.I):
                add_image(imgs, seen_keys, full_href, extra_skip_keys=extra_skip_keys)
    for img in node.find_all('img'):
        if _has_logo_hint(img) or _has_logo_hint(img.parent):
            continue
        for attr in ('data-original', 'data-src', 'data-image', 'data-url', 'src'):
            val = img.get(attr)
            if val:
                add_image(imgs, seen_keys, urljoin(base_url, val), extra_skip_keys=extra_skip_keys)
                break
    for m in IMG_EXT_RE.findall(str(node)):
        add_image(imgs, seen_keys, m, extra_skip_keys=extra_skip_keys)
    return imgs


def extract_links(content_nodes, base_url):
    links, seen = [], set()
    for node in content_nodes:
        if not node:
            continue
        for a in node.find_all('a', href=True):
            href = urljoin(base_url, a['href']).strip()
            parsed = urlparse(href)
            if parsed.scheme not in ('http', 'https', 'mailto'):
                continue
            if re.search(r'\.(?:jpg|jpeg|png|webp)(?:[?#]|$)', parsed.path, re.I):
                continue
            text = re.sub(r'\s+', ' ', a.get_text(' ', strip=True)).strip()
            key = (text.lower(), href.lower())
            if key in seen:
                continue
            seen.add(key)
            links.append({'text': text or href, 'href': href})
    return links


def scrape_page(session, url, allowed_sub_prefix=None, page_key=None, shared_menu_keys=None):
    r = session.get(url, timeout=25)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, 'html.parser')

    content_nodes = soup.select('.j-module') or [soup.select_one('#content') or soup.select_one('main') or soup.body]
    title = (soup.title.get_text(' ', strip=True).split(' - ')[0] if soup.title else '').strip()
    texts, seen_text_keys, images, seen_all_keys, sub_urls, groups = [], set(), [], set(), [], []
    current_group = None
    active_year = extract_year_range(title)

    # Voor de eerste 3 menu's (home, nieuws, activiteiten):
    # ontdubbel ook foto's/logo's die al in een eerder menu van deze 3 zijn verschenen.
    cross_menu_keys = shared_menu_keys if page_key in FIRST_THREE_KEYS else None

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

        node_images = extract_module_images(node, r.url, extra_skip_keys=cross_menu_keys)
        unique_node_images = []
        for im in node_images:
            ck = canonical_image_key(im)
            if ck not in seen_all_keys:
                if cross_menu_keys is not None and ck in cross_menu_keys:
                    continue
                seen_all_keys.add(ck)
                if cross_menu_keys is not None:
                    cross_menu_keys.add(ck)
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

    links = extract_links(content_nodes, r.url)
    return title, texts, images, sub_urls, groups, links


def main():
    out_path = Path(__file__).with_name('site-content.json')
    data = json.loads(out_path.read_text(encoding='utf-8')) if out_path.exists() else {'pages': {}}
    pages = data.setdefault('pages', {})

    session = requests.Session()
    session.headers['User-Agent'] = 'Mozilla/5.0 (compatible; FotoclubDeSprengenSync/2.1)'

    shared_menu_keys = set()
    updated = 0

    for key, route in ROOT_PAGES.items():
        try:
            prefix = SUB_PREFIX_BY_KEY.get(key)
            title, blocks, images, sub_urls, groups, links = scrape_page(
                session,
                BASE + route,
                allowed_sub_prefix=prefix,
                page_key=key,
                shared_menu_keys=shared_menu_keys,
            )

            seen_page_img_keys = {canonical_image_key(im) for im in images}
            seen_group_titles = {g['title'].strip().lower() for g in groups}

            if key in ('maandfoto', 'workshopfoto', 'estafette') and prefix:
                seen_subs = set()
                queue = collections.deque(sub_urls[:30])
                while queue:
                    sub_url = queue.popleft()
                    if sub_url in seen_subs:
                        continue
                    seen_subs.add(sub_url)
                    try:
                        sub_title, sub_blocks, sub_images, _, sub_groups, _ = scrape_page(
                            session, sub_url, allowed_sub_prefix=None, page_key=key
                        )
                        for im in sub_images:
                            ck = canonical_image_key(im)
                            if ck not in seen_page_img_keys:
                                seen_page_img_keys.add(ck)
                                images.append(im)
                        for sg in sub_groups:
                            gkey = sg['title'].strip().lower()
                            if gkey not in seen_group_titles:
                                seen_group_titles.add(gkey)
                                groups.append(sg)
                        if not sub_groups and sub_images:
                            stitle = sub_title or sub_url.rstrip('/').split('/')[-1].replace('-', ' ').title()
                            if stitle.strip().lower() not in seen_group_titles:
                                seen_group_titles.add(stitle.strip().lower())
                                groups.append({
                                    'title': stitle,
                                    'blocks': sub_blocks[:20],
                                    'images': sub_images[:120],
                                })
                    except Exception as sub_ex:
                        print(f'[WAARSCHUWING] {key} subpagina {sub_url}: {sub_ex}', file=sys.stderr)

            if blocks or images or groups:
                entry = {
                    'title': title or key.title(),
                    'blocks': blocks[:80],
                    'images': images[:120],
                    'links': links[:40],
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
            title, blocks, images, _, _, links = scrape_page(
                session, f'{BASE}/foto-s/fotopagina-s-leden/{slug}/'
            )
            if blocks or images:
                pages[key] = {'title': name, 'blocks': blocks, 'images': images, 'links': links[:40]}
                updated += 1
                print(f'[OK] {name}: {len(blocks)} regels, {len(images)} fotos')
        except Exception as ex:
            print(f'[FOUT] {name}: {ex}', file=sys.stderr)

    data['updated'] = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M UTC')
    out_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'Klaar! {updated} pagina’s bijgewerkt in {out_path.name}.')


if __name__ == '__main__':
    main()
