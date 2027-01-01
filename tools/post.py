import re, glob, sys
sys.argv=['x','site']
import mirror
from mirror import fetch_asset, seen
import os
files = glob.glob('site/_fc/cms/**/*.framercms', recursive=True)
urls=set()
for f in files:
    b=open(f,'rb').read()
    for m in re.finditer(rb'https://(framerusercontent\.com|fonts\.gstatic\.com)(/[^"\x00-\x20\\\'<>]+)', b):
        urls.add((m.group(1).decode(), m.group(2).decode('utf-8','replace')))
todo=[(h,p) for h,p in urls if not os.path.exists(mirror.local_path(h,p))]
print(len(urls), 'urls', len(todo), 'missing')
import concurrent.futures as cf
with cf.ThreadPoolExecutor(16) as ex: list(ex.map(lambda hp: fetch_asset(*hp), todo))
print('failed', mirror.failed[:5])
OLD=b'https://framerusercontent.com/'; NEW=b'/'+b'./'*12+b'_fcx/'
assert len(OLD)==len(NEW), (len(OLD),len(NEW))
for f in files:
    b=open(f,'rb').read(); open(f,'wb').write(b.replace(OLD,NEW))
print('rewrote', len(files))
