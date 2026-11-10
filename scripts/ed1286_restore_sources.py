"""Restore only the four frozen public prose bodies, enforcing recorded hashes."""
from ed1286_common import *
import html, urllib.request
def run():
    for b in read(R/'SOURCES.json')['books']:
        dest=ROOT/b['body']['path']
        if dest.exists() and pin(dest)==b['body']:continue
        raw=ROOT/b['raw']['path']
        if not raw.exists():
            req=urllib.request.Request(b['url'],headers={'User-Agent':'Mozilla/5.0 (public prose puzzle research)'})
            raw.write_bytes(urllib.request.urlopen(req,timeout=30).read())
        assert pin(raw)==b['raw'],'PUBLIC_CAPTURE_CHANGED: exact original raw capture required'
        s=raw.read_text(encoding='utf-8-sig')
        if b['language']=='en':
            lo=re.search(r'\*\*\* START OF .*?\*\*\*',s);hi=re.search(r'\*\*\* END OF .*?\*\*\*',s);body=s[lo.end():hi.start()]
        else:
            ps=[html.unescape(re.sub('<[^>]+>','',v)).strip() for v in re.findall(r'<p\b[^>]*>(.*?)</p>',s,re.S)]
            ps=[v for v in ps if len(v)>160 and len(v.split())>25];body='\n\n'.join(ps)+'\n'
        dest.write_text(body);assert pin(dest)==b['body'],'BODY_HASH_MISMATCH'
    print('Four exact frozen public bodies verified.')
if __name__=='__main__':run()
