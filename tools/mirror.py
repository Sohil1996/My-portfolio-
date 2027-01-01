#!/usr/bin/env python3
"""Mirror the published Framer site into a self-contained static folder.

Usage: python3 mirror.py <out_dir>
Downloads every page listed in the sitemap plus every asset they reference
(Framer runtime modules, CMS data, images, fonts) and rewrites URLs so the
site is served entirely from its own domain.
"""
import os, re, sys, urllib.parse, urllib.request, urllib.error, concurrent.futures as cf

SITE = "https://sohil.framer.ai"
NEW_ORIGIN = "https://sohil.site"
OUT = sys.argv[1] if len(sys.argv) > 1 else "site"
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/537.36 Chrome/126 Safari/537.36"}

HOSTS = {
    "framerusercontent.com": "_fc",
    "fonts.gstatic.com": "_gf",
}
ASSET_RE = re.compile(r"https://(framerusercontent\.com|fonts\.gstatic\.com)(/[^\s\"'()<>\\`]*)")
REL_RE = re.compile(r"""["'`](\./[\w.\-/]+\.(?:mjs|js|json|framercms|css|wasm))["'`]""")
NEWURL_RE = re.compile(r"new URL\(`(\./[^`]+)`,\s*`(https://framerusercontent\.com/[^`]+)`\)(\.href\.replace\(`/modules/`,`/cms/`\))?")
TEXT_EXT = (".mjs", ".js", ".json", ".css", ".html", ".svg", ".txt")


def get(url, allow_404=False):
    req = urllib.request.Request(url, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.read()
    except urllib.error.HTTPError as e:
        if allow_404 and e.code == 404:
            return e.read()
        raise


def local_path(host, path):
    path = urllib.parse.unquote(path.split("?")[0].split("#")[0])
    return os.path.join(OUT, HOSTS[host], path.lstrip("/"))


seen = set()
failed = []


def fetch_asset(host, path):
    clean = path.split("?")[0].split("#")[0]
    key = (host, clean)
    if key in seen or not clean or clean.endswith("/"):
        return []
    seen.add(key)
    dest = local_path(host, clean)
    url = f"https://{host}{clean}"
    try:
        data = get(url)
    except Exception as e:  # noqa
        failed.append(f"{url} {e}")
        return []
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    found = []
    if clean.endswith(TEXT_EXT):
        text = data.decode("utf-8", "replace")
        found += [(m.group(1), m.group(2)) for m in ASSET_RE.finditer(text)]
        base = clean.rsplit("/", 1)[0]
        for m in NEWURL_RE.finditer(text):
            u = urllib.parse.urljoin(m.group(2), m.group(1))
            if m.group(3):
                u = u.replace("/modules/", "/cms/")
            p = urllib.parse.urlparse(u)
            if p.netloc in HOSTS:
                found.append((p.netloc, p.path))
        for m in REL_RE.finditer(text):
            rel = os.path.normpath(os.path.join(base, m.group(1))).replace("\\", "/")
            found.append((host, rel))
        text = rewrite(text)
        data = text.encode("utf-8")
    with open(dest, "wb") as f:
        f.write(data)
    return found


def rewrite(text):
    for host, prefix in HOSTS.items():
        text = text.replace(f"https://{host}/", f"/{prefix}/")
    return text


def crawl(initial):
    queue = list(initial)
    with cf.ThreadPoolExecutor(16) as ex:
        while queue:
            batch, queue = queue, []
            for res in ex.map(lambda hp: fetch_asset(*hp), batch):
                queue += [x for x in res if (x[0], x[1].split("?")[0]) not in seen]


def clean_html(html, route):
    html = re.sub(r'<script[^>]*events\.framer\.com[^>]*></script>', "", html)
    html = re.sub(r'<div id="__framer-badge-container">.*?</div>', "", html, flags=re.S)
    html = html.replace(SITE, NEW_ORIGIN)
    html = html.replace("<!-- Made in Framer · framer.com -->", "")
    html = rewrite(html)
    html = re.sub(r'<script>try\{if\(localStorage\.getItem\("__framer_force_showing_editorbar_since"\).*?</script>', "", html, flags=re.S)
    html = re.sub(r'(<meta (?:property|name)="(?:og:image|twitter:image)" content=")/_fc/', r"\1" + NEW_ORIGIN + "/_fc/", html)
    return html


def main():
    os.makedirs(OUT, exist_ok=True)
    sitemap = get(SITE + "/sitemap.xml").decode()
    routes = sorted({urllib.parse.urlparse(u).path or "/" for u in re.findall(r"<loc>([^<]+)</loc>", sitemap)})
    routes += ["/404"]
    assets = []
    for route in routes:
        try:
            html = get(SITE + route, allow_404=(route == "/404")).decode("utf-8")
        except Exception as e:  # noqa
            failed.append(f"{route} {e}")
            continue
        assets += [(m.group(1), m.group(2)) for m in ASSET_RE.finditer(html)]
        dest = os.path.join(OUT, "404.html") if route == "/404" else os.path.join(OUT, route.lstrip("/"), "index.html")
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with open(dest, "w") as f:
            f.write(clean_html(html, route))
        print("page", route)
    crawl(assets)
    print(f"{len(routes)} pages, {len(seen)} assets, {len(failed)} failed")
    for f in failed[:50]:
        print("FAILED", f)


if __name__ == "__main__":
    main()
