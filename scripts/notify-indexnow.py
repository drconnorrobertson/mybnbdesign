"""Notify IndexNow about new, modified, or retired canonical sitemap URLs."""
import argparse
import gzip
import json
from pathlib import Path
import time
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET

ENDPOINT = 'https://api.indexnow.org/indexnow'
BATCH_SIZE = 1000


def fetch(url):
    with urlopen(Request(url, headers={'User-Agent': 'SiteDiscovery/1.0'}), timeout=45) as response:
        return response.read()


def inventory(host):
    base = 'https://' + host
    robots = fetch(base + '/robots.txt').decode()
    pending = [line.split(':', 1)[1].strip() for line in robots.splitlines()
               if line.lower().startswith('sitemap:')]
    seen = set()
    pages = {}
    while pending:
        sitemap = pending.pop()
        if sitemap in seen:
            continue
        if urlsplit(sitemap).netloc != host or urlsplit(sitemap).scheme != 'https':
            raise ValueError('Unexpected sitemap host: ' + sitemap)
        seen.add(sitemap)
        document = ET.fromstring(fetch(sitemap))
        for entry in document:
            loc = entry.find('{*}loc')
            if loc is None or not loc.text:
                continue
            url = loc.text.strip()
            parsed = urlsplit(url)
            if parsed.netloc != host or parsed.scheme != 'https' or parsed.query or parsed.fragment:
                raise ValueError('Unexpected sitemap URL: ' + url)
            if entry.tag.endswith('sitemap'):
                pending.append(url)
            elif entry.tag.endswith('url'):
                lastmod = entry.findtext('{*}lastmod') or ''
                pages[url] = max(lastmod, pages.get(url, ''))
    if not pages:
        raise ValueError('No public sitemap URLs found')
    return pages


def save_state(path, state):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix('.tmp')
    temp.write_text(json.dumps(state, sort_keys=True, separators=(',', ':')))
    temp.replace(path)


def send(host, key, urls):
    data = json.dumps({'host': host, 'key': key, 'keyLocation': f'https://{host}/{key}.txt',
                       'urlList': urls}).encode()
    request = Request(ENDPOINT, data=data, headers={'Content-Type': 'application/json; charset=utf-8'},
                      method='POST')
    for attempt in range(3):
        try:
            with urlopen(request, timeout=60) as response:
                if response.status not in (200, 202):
                    raise RuntimeError(f'Unexpected IndexNow status {response.status}')
                return response.status
        except HTTPError as error:
            if error.code == 429:
                raise RuntimeError('IndexNow rate limit reached; remaining URLs will retry next run') from error
            if error.code < 500 or attempt == 2:
                raise
            time.sleep(5 * (attempt + 1))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('host')
    parser.add_argument('key')
    parser.add_argument('state', type=Path)
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--seed', type=Path)
    args = parser.parse_args()
    if fetch(f'https://{args.host}/{args.key}.txt').decode().strip() != args.key:
        raise ValueError('Public IndexNow key verification failed')
    current = inventory(args.host)
    if args.state.exists():
        previous = json.loads(args.state.read_text())
    elif args.seed:
        previous = json.loads(gzip.decompress(args.seed.read_bytes()))
    else:
        previous = {}
    changed = sorted(url for url, date in current.items() if previous.get(url) != date)
    retired = sorted(previous.keys() - current.keys())
    # Removed sitemap URLs may still exist legitimately; notify only confirmed 404/410 or redirects.
    verified_retired = []
    for url in retired:
        try:
            with urlopen(Request(url, method='HEAD'), timeout=20) as response:
                if response.geturl() != url:
                    verified_retired.append(url)
        except HTTPError as error:
            if error.code in (404, 410):
                verified_retired.append(url)
            else:
                raise
    urls = changed + verified_retired
    print(f'{args.host}: {len(current)} sitemap URLs, {len(changed)} new/updated, {len(verified_retired)} retired', flush=True)
    if args.dry_run:
        return
    for start in range(0, len(urls), BATCH_SIZE):
        batch = urls[start:start + BATCH_SIZE]
        status = send(args.host, args.key, batch)
        for url in batch:
            if url in current:
                previous[url] = current[url]
            else:
                previous.pop(url, None)
        save_state(args.state, previous)
        print(f'IndexNow HTTP {status}: {len(batch)} URLs accepted', flush=True)
    save_state(args.state, current)
    print(f'IndexNow completed: {len(urls)} URLs submitted', flush=True)


if __name__ == '__main__':
    main()
