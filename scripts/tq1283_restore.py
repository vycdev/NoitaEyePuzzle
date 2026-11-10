"""Restore the primary public bodies and exact synthetic inputs, not fitted outputs.

No historical clock is reset and no solver is run. Existing files must match
their original hashes; changed public bodies are an explicit restoration error.
"""
from tq1283_v2_common import *
from tq1283_v2_model import source
import urllib.request
def put_if_missing(path,obj,expected):
    blob=(json.dumps(obj,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+'\n').encode()
    assert hashlib.sha256(blob).hexdigest()==expected['sha256'],('REGENERATION_MISMATCH',str(path))
    if Path(path).exists():assert pin(path)==expected
    else:write(path,obj)
def restore_bodies():
    for b in read(R/'SOURCES.json')['books']:
        dest=ROOT/b['body']['path']
        if dest.exists():assert pin(dest)==b['body'];continue
        req=urllib.request.Request(b['url'],headers={'User-Agent':'Mozilla/5.0 (public puzzle corpus restoration)'})
        raw=urllib.request.urlopen(req,timeout=40).read();s=raw.decode('utf-8-sig')
        if b['id'].startswith('PG:'):
            lo=re.search(r'\*\*\* START OF .*?\*\*\*',s);hi=re.search(r'\*\*\* END OF .*?\*\*\*',s);assert lo and hi
            text=s[lo.end():hi.start()]
        else:
            ps=[html.unescape(re.sub('<[^>]+>','',v)).strip() for v in re.findall(r'<p\b[^>]*>(.*?)</p>',s,re.S)]
            ps=[v for v in ps if len(v)>160 and len(v.split())>25];text='\n\n'.join(ps)+'\n'
        assert hashlib.sha256(text.encode()).hexdigest()==b['body']['sha256'],('PUBLIC_BODY_CHANGED',b['id'])
        dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(text);assert pin(dest)==b['body']
        rawdest=ROOT/b['raw']['path']
        if not rawdest.exists() and hashlib.sha256(raw).hexdigest()==b['raw']['sha256']:
            rawdest.parent.mkdir(parents=True,exist_ok=True);rawdest.write_bytes(raw)
def run():
    restore_bodies();protocol=read(R/'PROTOCOL.json');specs={s['tag']:s for s in protocol['stage1']};captured={}
    for line in (R/'INPUTS.jsonl').read_text().splitlines():
        row=json.loads(line);captured[row['tag']]=row
    out=[]
    for row in read(R/'SUMMARY.json')['rows']:
        tag=row['tag'];n=row['p'];lang=row['language'];frac=0 if row['known_letters']==0 else .5 if row['known_letters']==511 else .75
        base=tag.split('_known')[0]
        if base in specs:
            s=specs[base];seed=s['seed'];kind=s['kind'];book_index=s['book_index']
        elif re.fullmatch(r'(known)?fresh\d+_(\d+|shuffle|free)',tag):
            suffix=tag.rsplit('_',1)[1];i=10 if suffix=='shuffle' else 11 if suffix=='free' else int(suffix)
            seed=1283010000000+100*n+i;kind='shuffled' if i==10 else 'free' if i==11 else 'plant';book_index=0 if i==10 else 1 if i==11 else i%2
        else:
            suffix=tag.rsplit('_',1)[1];i=10 if suffix=='shuffle' else 0 if lang=='en' else 1
            seed=1283000000000+1000*n+i;kind='shuffled' if i==10 else 'plant';book_index=(37,47,59,71,83).index(n)%2 if i==10 else i
        b=[b for b in read(R/'SOURCES.json')['books'] if b['language']==lang and b['role']=='plant'][book_index%2]
        pt,draws=source((ROOT/b['body']['path']).read_text(),seed,kind=='shuffled');law='C0nd' if kind=='free' else 'L1249';key,tries=keygen(seed+10**13,n,law=law)
        p=dict(n=n,a=27,readers=readers(n),ciphertext=encrypt(pt,key,n),crib=[[x if t<int(frac*len(rr)) else None for t,x in enumerate(rr)] for rr in pt],language=lang)
        ans=dict(key=key,plaintext=pt,seed=seed,law=law,book=b['id'],draw_offsets=draws,rejection_attempts=tries)
        put_if_missing(G/'inputs'/(tag+'.json'),p,captured[tag]['input']);put_if_missing(G/'answers'/(tag+'.json'),ans,captured[tag]['answer']);out.append(tag)
    print(json.dumps(dict(status='PASS',exact_inputs_and_synthetic_answers=len(out),fitted_outputs_not_recreated=True,historical_receipts_unchanged=True)))
if __name__=='__main__':run()
