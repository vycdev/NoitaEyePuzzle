"""Snapshot and restore only TCSYNC-owned synthetic materials; no searches."""
import os, sys
if len(sys.argv)>1 and sys.argv[1]=='restore':
    os.environ['SY1303_RESTORATION_ONLY']='1'
from sy1303_common import *
import html, re, unicodedata
ABC='abcdefghijklmnopqrstuvwxyz '
L=[98,102,117,101,136,123,118,119,113]
NODES=[(2,[(0,1,2),(3,4,5,6,7,8)]),(5,[(3,),(4,6,7,8),(5,)]),(9,[(4,),(6,7,8)]),(20,[(6,),(7,),(8,)]),(24,[(0,),(1,),(2,)])]
defs(ROOT/'scripts/tq1283_common.py',{'normalize'},globals())
defs(ROOT/'scripts/tq1283_model.py',{'Union','source'},globals())

def snapshot():
    clock('materials_snapshot_before');stage=read(R/'STAGE0.json')
    providers=['results/tcdeck_1292_20261111/RESERVATIONS1292.json','results/tcwall_1299_20261111/RESERVATIONS.json','results/tcladder_1283_20261110/v2/SOURCES.json']
    books=[b for f in providers for b in read(ROOT/f)['books']]
    specs=[];saved={}
    for row in stage['rows']:
        tag=row['tag'];ans=read(G/'answers'/(tag+'.json'))
        b=next(b for b in books if b['id']==ans['book'])
        if b['id'] not in saved:
            src=ROOT/b['body']['path']
            if not src.exists(): src=Path('/Users/vycdev/code/NoitaEyePuzzle')/b['body']['path']
            assert pin(src)['sha256']==b['body']['sha256']
            dst=G/'books'/('body'+str(len(saved))+'.txt');dst.parent.mkdir(parents=True,exist_ok=True)
            dst.write_bytes(src.read_bytes());saved[b['id']]=dict(b,original_body=b['body'],body=pin(dst))
        specs.append(dict(tag=tag,p=row['p'],language=row['language'],book=ans['book'],
            metadata={k:v for k,v in ans.items() if k not in ('key','plaintext')},
            input=pin(G/'inputs'/(tag+'.json')),answer=pin(G/'answers'/(tag+'.json')),trace=row['trace']))
    dump('MATERIALS',dict(utc=utc(),books=list(saved.values()),cases=specs,
        source_code=pin(ROOT/'scripts/tq1283_model.py'),
        geometry=pin(ROOT/'results/eyegeom_1279_20261110/EYE_GEOMETRY.json'),
        public_source_provider_receipts=[pin(ROOT/f) for f in providers],
        regeneration=[PY+' -B scripts/sy1303_materials.py restore',PY+' -B scripts/sy1303_replay.py'],
        dependencies='Python3.12 standard library; no solver, LM, numpy or installation needed.',
        source_restoration='Owned body copies are ignored. If absent, restore command fetches exact frozen public URLs, verifies SHA256, writes only under generated/sy1303/books/.',
        no_new_fresh_cases=True))
    checkpoint('MATERIALS')

def restore():
    clock('materials_restore_before');m=read(R/'MATERIALS.json')
    assert pin(ROOT/m['source_code']['path'])==m['source_code']
    assert pin(ROOT/m['geometry']['path'])==m['geometry']
    for b in m['books']:
        path=ROOT/b['body']['path']
        if not path.exists():
            import urllib.request
            clock('public_body_restore',book=b['id'])
            req=urllib.request.Request(b['url'],headers={'User-Agent':'Mozilla/5.0 (frozen synthetic puzzle corpus restoration)'})
            s=urllib.request.urlopen(req,timeout=40).read().decode('utf-8-sig').replace('\r\n','\n').replace('\r','\n')
            if b['id'].startswith('PG:'):
                lo=re.search(r'\*\*\* START OF .*?\*\*\*',s);hi=re.search(r'\*\*\* END OF .*?\*\*\*',s)
                assert lo and hi;body=s[lo.end():hi.start()]
            else:
                ps=[html.unescape(re.sub('<[^>]+>','',v)).strip() for v in re.findall(r'<p\b[^>]*>(.*?)</p>',s,re.S)]
                body='\n\n'.join(v for v in ps if len(v)>160 and len(v.split())>25)+'\n'
            assert hashlib.sha256(body.encode()).hexdigest()==b['body']['sha256']
            path.parent.mkdir(parents=True,exist_ok=True);path.write_text(body)
        assert pin(path)==b['body']
    from sy1303_stage0 import trace
    for case in m['cases']:
        b=next(b for b in m['books'] if b['id']==case['book']);seed=case['metadata']['seed'];n=case['p']
        pt,draws=source((ROOT/b['body']['path']).read_text(),seed)
        key,tries=keygen(seed+10**13,n)
        if 'draw_offsets' in case['metadata']: assert draws==case['metadata']['draw_offsets']
        if 'rejection_attempts' in case['metadata']: assert tries==case['metadata']['rejection_attempts']
        ans=dict(case['metadata'],plaintext=pt,key=key)
        p=dict(n=n,a=27,readers=readers(n),language=case['language'],ciphertext=encrypt(pt,key,n),crib=pt)
        marks,ct=trace(pt,key,n);assert ct==p['ciphertext']
        for field,data in (('input',p),('answer',ans),('trace',marks)):
            expected=case[field];path=ROOT/expected['path']
            raw=(json.dumps(data,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+'\n').encode()
            assert hashlib.sha256(raw).hexdigest()==expected['sha256'],(case['tag'],field)
            if path.exists(): assert path.read_bytes()==raw
            else: path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw)
    dump('RESTORATION_CHECK',dict(status='PASS',utc=utc(),exact_packets=6,exact_answers=6,exact_traces=6,
        solver_calls=0,fresh_cases=0,source_bodies=len(m['books'])))
    checkpoint('RESTORATION')
    print('PASS: six packets, six answers and six traces regenerated exactly; zero solver calls.')

if __name__=='__main__': globals()[sys.argv[1]]()
