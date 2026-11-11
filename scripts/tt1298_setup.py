"""Restore exact public 1283 v2 practice inputs under owned paths, then verify."""
from tt1298_common import *
import numpy as np
defs(ROOT/'scripts/tq1283_model.py',{'train','lm_score','source','Union'},globals())
defs(ROOT/'scripts/tq1283_child.py',{'native_input','parse'},globals())
defs(ROOT/'scripts/tq1283_replay.py',{'physical','projection'},globals())
def run():
    clock('stage0_before')
    protocol=read(OLD/'PROTOCOL.json');checked=[]
    for row in protocol['pins']+[protocol['LM'],protocol['sources']]:
        assert pin(ROOT/row['path'])==row,('PIN_MISMATCH',row['path']);checked.append(row)
    books=read(OLD/'SOURCES.json')['books'];owned=[];restored=[]
    for b in books:
        src=ROOT/b['body']['path']
        if not src.exists():src=Path('/Users/vycdev/code/NoitaEyePuzzle')/b['body']['path']
        assert src.exists(),('MISSING_PUBLIC_BODY',b['id'])
        blob=src.read_bytes();assert hashlib.sha256(blob).hexdigest()==b['body']['sha256']
        dest=G/'books'/Path(b['body']['path']).name;dest.write_bytes(blob)
        owned.append(dict(b,body=pin(dest)));restored.append(dict(id=b['id'],sha256=b['body']['sha256'],bytes=len(blob)))
    dump('SOURCES',dict(books=owned,origin=pin(OLD/'SOURCES.json')))
    train()
    for model,old in zip(read(R/'LM.json')['models'],read(OLD/'LM.json')['models']):
        # Both native and NPZ archives reproduce the committed v2 hashes.
        assert model['native_table']['sha256']==old['native_table']['sha256']
        assert model['tables']['sha256']==old['tables']['sha256']
        a=np.load(ROOT/model['tables']['path']);oldpath=Path('/Users/vycdev/code/NoitaEyePuzzle')/old['tables']['path']
        if oldpath.exists():
            z=np.load(oldpath);assert all(np.array_equal(a[k],z[k]) for k in a)
    captured={json.loads(line)['tag']:json.loads(line) for line in (OLD/'INPUTS.jsonl').read_text().splitlines()}
    specs={s['tag']:s for s in protocol['stage1']};replay=[];roundtrips=[]
    for row in read(OLD/'SUMMARY.json')['rows']:
        tag=row['tag'];base=tag.split('_known')[0]
        if base in specs:s=specs[base];seed=s['seed'];kind=s['kind'];bi=s['book_index']
        else:
            suffix=tag.rsplit('_',1)[1];i=10 if suffix=='shuffle' else 11 if suffix=='free' else int(suffix)
            seed=1283010000000+100*29+i;kind='shuffled' if i==10 else 'free' if i==11 else 'plant';bi=0 if i==10 else 1 if i==11 else i%2
        b=[b for b in owned if b['language']==row['language'] and b['role']=='plant'][bi%2]
        pt,draws=source((ROOT/b['body']['path']).read_text(),seed,kind=='shuffled')
        law='C0nd' if kind=='free' else 'L1249';key,tries=keygen(seed+10**13,29,law=law)
        frac=0 if row['known_letters']==0 else .5 if row['known_letters']==511 else .75
        p=dict(n=29,a=27,readers=readers(29),ciphertext=encrypt(pt,key,29),crib=[[x if t<int(frac*len(rr)) else None for t,x in enumerate(rr)] for rr in pt],language=row['language'])
        ans=dict(key=key,plaintext=pt,seed=seed,law=law,book=b['id'],draw_offsets=draws,rejection_attempts=tries)
        for name,obj in (('inputs',p),('answers',ans)):
            dest=G/name/(tag+'.json');write(dest,obj);expected=captured[tag]['input' if name=='inputs' else 'answer'];assert pin(dest)['sha256']==expected['sha256'],('REGEN_MISMATCH',tag,name)
        assert physical(pt,key,29)==p['ciphertext'] and decrypt(p['ciphertext'],key,29)==pt
        # Historical outputs are supplied synthetic receipts explicitly authorized here.
        oldout=Path('/Users/vycdev/code/NoitaEyePuzzle/generated/tq1283/v2/outputs')/(tag+'.json')
        out=read(oldout);seal=read(OLD/(row['seal']+'.json'));expected=next(r['output'] for r in seal['rows'] if r['tag']==tag)
        assert hashlib.sha256(oldout.read_bytes()).hexdigest()==expected['sha256']
        check=projection(p,out['key']);assert check['text']==out['plaintext'] and abs(check['objective']-out['objective'])<1e-7
        correct=sum(x==y for rr,tt in zip(pt,out['plaintext']) for x,y in zip(rr,tt));names=sum(x==y for x,y in zip(key['q'],out['key']['q']))
        assert correct==row['characters_correct'] and names==row['names_correct'] and certificate(p,out['key'],out['plaintext'])==row['certified']
        assert abs(lm_score(pt,row['language'])-row['oracle_LM'])<1e-7
        replay.append(dict(tag=tag,correct=correct,names=names,legal=row['certified'],LM=out['lm']))
        if tag in ('p29_en','p29_fi','p29_shuffle'):roundtrips.append(dict(tag=tag,characters=1027,physical=True,push_inverse=True))
    # Null readability data are pinned public training text, not puzzle answers.
    for b in read(ROOT/'results/tcladder_1283_20261110/READABILITY.json')['training']:
        src=Path('/Users/vycdev/code/NoitaEyePuzzle')/b['path'];dest=G/'books'/Path(b['path']).name
        dest.write_bytes(src.read_bytes());assert pin(dest)['sha256']==b['sha256']
    dump('STAGE0_PRECHECK',dict(status='PASS',start_utc=START.isoformat(),checked_pins=checked,public_bodies=restored,LM_native_hashes_exact=True,roundtrips=roundtrips,primary_replay=replay))
    clock('stage0_precheck_after')
if __name__=='__main__':run()
