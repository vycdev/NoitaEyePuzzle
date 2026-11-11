"""Restore frozen1299 source/input/selected data without rerunning searches.

Upstream prerequisite, only if its ignored data is missing:
  python -B scripts/td1292_audit.py --restore
Then:
  python -B scripts/tw1299_restore.py --fetch-sources
No reservation scan runs: the saved source IDs, aliases and seeds stay frozen.
Intermediate tables, native traces and raw TCROUND timing bytes are not restored.
"""
from tw1299_run import *

def run(fetch_sources=False):
    manifest={v['path']:v for v in read(R/'BULK_MANIFEST.json')['files']}
    restored=[]
    def put(path,data,expected=None):
        if expected is None:expected=manifest[str(path.relative_to(ROOT))]
        assert hashlib.sha256(data).hexdigest()==expected['sha256'],('RESTORE_HASH_MISMATCH',str(path))
        if path.exists():assert path.read_bytes()==data
        else:path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(data);restored.append(str(path.relative_to(ROOT)))
    def putjson(path,obj):put(path,(json.dumps(obj,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+'\n').encode())
    upstream=read(ROOT/'results/tcdeck_1292_20261111/SOURCES.json')['books']+read(ROOT/'results/tcdeck_1292_20261111/RESERVATIONS1292.json')['books']
    for b in read(R/'SOURCES.json')['books']+read(R/'RESERVATIONS.json')['books']:
        dest=ROOT/b['body']['path']
        if dest.exists():assert pin(dest)==b['body'];continue
        other=next((v for v in upstream if v['id']==b['id'] and v['body']['sha256']==b['body']['sha256'] and (ROOT/v['body']['path']).exists()),None)
        if other:data=(ROOT/other['body']['path']).read_bytes()
        else:
            assert fetch_sources,('PUBLIC_SOURCE_MISSING_USE_FETCH_SOURCES',b['id'])
            req=urllib.request.Request(b['url'],headers={'User-Agent':'Mozilla/5.0 (frozen public puzzle corpus restoration)'})
            s=urllib.request.urlopen(req,timeout=40).read().decode('utf-8-sig').replace('\r\n','\n').replace('\r','\n')
            if b['id'].startswith('PG:'):
                lo=re.search(r'\*\*\* START OF .*?\*\*\*',s);hi=re.search(r'\*\*\* END OF .*?\*\*\*',s);assert lo and hi;body=s[lo.end():hi.start()]
            else:
                ps=[html.unescape(re.sub('<[^>]+>','',v)).strip() for v in re.findall(r'<p\b[^>]*>(.*?)</p>',s,re.S)];body='\n\n'.join(v for v in ps if len(v)>160 and len(v.split())>25)+'\n'
            data=body.encode()
        put(dest,data,b['body'])
    saved_lm=read(R/'LM.json')
    if any(not (ROOT/v[f]['path']).exists() for v in saved_lm['models'] for f in ('tables','native_table')):
        ns=dict(globals(),dump=lambda *args:None);defs(ROOT/'scripts/tq1283_model.py',{'train'},ns);ns['train']()
    for v in saved_lm['models']:
        for field in ('tables','native_table'):assert pin(ROOT/v[field]['path'])==v[field]
    records=[json.loads(v) for v in (R/'INPUTS.jsonl').read_text().splitlines()]
    for rec in records:
        b=next(b for b in read(R/'RESERVATIONS.json')['books'] if b['id']==rec['book']);seed=rec['seed'];pt,draws=source((ROOT/b['body']['path']).read_text(),seed)
        key,tries=keygen(seed+10**13,59);p=dict(n=59,a=27,readers=readers(59),ciphertext=encrypt(pt,key,59),crib=pt,language=b['language'])
        a=dict(key=key,plaintext=pt,seed=seed,book=b['id'],draw_offsets=draws,rejection_attempts=tries,kind='plant')
        putjson(ROOT/rec['input']['path'],p);putjson(ROOT/rec['answer']['path'],a)
    for name in ('archived_en59','archived2_en59'):
        for role in ('inputs','answers'):
            dest=G/role/(name+'.json');src=ROOT/'generated/td1292'/role/'p59_en_100.json'
            assert src.exists(),('RESTORE_UPSTREAM1292_FIRST',str(src));put(dest,src.read_bytes())
    for rel,expected in manifest.items():
        path=ROOT/rel
        if path.parent!=G/'inputs' or path.suffix!='.json':continue
        name=path.stem
        if name.rsplit('_',1)[-1] not in ('A','B','C'):continue
        case,arm=name.rsplit('_',1);base=read(G/'inputs'/(case+'.json'));a=read(G/'answers'/(case+'.json'));p=dict(base,arm=arm)
        if arm=='B':p['fixed_q']=a['key']['q']
        if arm=='C':p['fixed_T']=a['key']['T']
        putjson(path,p)
    for row in read(R/'SELECTIONS.json')['rows']:
        p=read(G/'inputs'/(row['tag']+'.json'));out=dict(row['record']);out['plaintext']=projection(p,out['key'])['plaintext']
        putjson(ROOT/row['output']['path'],out)
        assert certificate(p,out['key'],out['plaintext'])==out['certificate']
    print(json.dumps(dict(status='PASS',primary_selections=len(read(R/'SELECTIONS.json')['rows']),restored_files=restored,solver_calls=0)))

if __name__=='__main__':run('--fetch-sources' in sys.argv)
