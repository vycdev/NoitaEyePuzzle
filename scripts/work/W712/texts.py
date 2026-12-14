"""Public text audit of card applications and version-specific RNG dependencies."""
import collections
import hashlib
import json
import re
import sys
import time
from pathlib import Path
from urllib.parse import quote

from history import G,R,RAW,NAMES,oid,read,save

NON_TEXT=set('.png .jpg .jpeg .ttf .dll .pyc .pdb .lib .exe .ico .gif .bmp .otf .wav .mp3 .ogg .a .obj .tga .zip .pdf .psd'.split())
KEY=re.compile(r'rand|shuffl|seed|16807|2147483647|\brng\b|\blgm\b|\bdeal|pop_back|\bswap\b|vectorremove|sample\(|nextcard|prevcard|srand',re.I)
CARD=re.compile(r'deck|card|pile|mnemon|\bhand\b|\bdeal|\bpack\b|\b(sort|reverse|erase|pop|choice)\s*\(',re.I)


def fetch(repo,c,p,b=None):
    f=G/b if b else G/(c+'_'+p.replace('/','_'))
    buf=read(f,RAW+repo+'/'+c+'/'+quote(p))
    assert b is None or oid('blob',buf)==b
    return buf


def decode(raw):
    if raw.startswith((b'\xff\xfe',b'\xfe\xff')):
        return raw.decode('utf-16')
    assert b'\0' not in raw
    try:
        return raw.decode('utf-8-sig')
    except UnicodeError:
        return raw.decode('latin1')


def scan(repo):
    rows=json.loads((G/(repo+'.paths')).read_text())
    index={}
    found={}
    for p,b,n,mode,cs in sorted(rows,key=lambda a:('viewer' not in a[0],a[0])):
        status='text'
        if mode=='160000':
            status='gitlink'
        elif Path(p).suffix.lower() in NON_TEXT:
            status='asset'
        elif n>350000:
            status='oversize'
        row=[p,b,n,cs[0],len(cs),status]
        index.setdefault(b,[]).append(row)
        if status!='text' or b in found:
            continue
        buf=fetch(repo,cs[0],p,b)
        assert len(buf)==n
        txt=decode(buf)
        matches=[[],[]]
        for i,s in enumerate(txt.splitlines(),1):
            for j,rx in enumerate((KEY,CARD)):
                if rx.search(s):
                    matches[j].append(i)
        found[b]=[hashlib.sha256(buf).hexdigest(),matches]
        if len(found)%50==0:
            print(repo,len(found),flush=True)
    save(R/(repo+'.json'),dict(rows=sum(index.values(),[]),blobs=found))
    print(repo,collections.Counter(x[5] for rows in index.values() for x in rows),
          len(found),sum((G/b).stat().st_size for b in found),flush=True)


def show(repo,mode=0,pattern='.'):
    data=json.loads((R/(repo+'.json')).read_text())
    for p,b,n,c,k,status in data['rows']:
        if status!='text' or not re.search(pattern,p,re.I):
            continue
        matches=data['blobs'][b][1][mode]
        if not matches:
            continue
        lines=decode((G/b).read_bytes()).splitlines()
        print(p,b[:9],c[:9],k,len(matches))
        for i in matches:
            print(f'  {i} {lines[i-1].strip()[:160]}')

if __name__=='__main__':
    start=time.monotonic()
    for repo in sys.argv[1:] or NAMES:
        scan(repo)
    print('elapsed',time.monotonic()-start)
