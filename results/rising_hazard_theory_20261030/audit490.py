"""Read-only final replay; no new group, parameter, or source draw."""
from common490 import *
from model490 import PAIRS
from pilot490 import rates,bootstrap
import numpy as np
def direct_counter(S):
    o=[0]*64;r=[0]*64;f=[0]*64;opp=[0]*64
    for (i,j,published_d) in PAIRS:
        # Derive the fork from the synthetic carrier, independent of its metadata.
        d=next(t for t,(a,b) in enumerate(zip(S[i],S[j])) if a!=b)
        assert d==published_d;first=None
        for ell in range(1,65):
            t=d+ell
            if t>=min(len(S[i]),len(S[j])):break
            opp[ell-1]+=1;hit=S[i][t]==S[j][t];o[ell-1]+=hit
            if first is None:
                r[ell-1]+=1
                if hit:f[ell-1]+=1;first=ell
    return dict(occ=o,risk=r,first=f,opportunities=opp)
def inverse_decode(key,seq):
    n=len(key['deck']);loc=[0]*n
    for i,a in enumerate(key['deck']):loc[a]=i
    inv=[]
    for u in key['actions']:
        q=[0]*n
        for i,x in enumerate(u):q[x]=i
        inv.append(q)
    index={site:a for a,site in enumerate(key['read'])};out=[]
    for c in seq:
        a=index[loc[c]];out.append(a);loc=[inv[a][v] for v in loc]
    return out
def natural_recount():
    # A completely different grouping: Python literal 10-byte slices, not a hash.
    # One entire book plus deterministic 20k-character excerpts of every book.
    records=[];natur=read('NATURAL_K.json')
    for z,b in enumerate(natur['books']):
        src=GEN/f"book{b['book']}.bin";whole=src.read_bytes();s=whole if z==0 else whole[:20000]
        ctx={}
        for at in range(10,len(s)-128):ctx.setdefault(s[at-10:at],[]).append(at)
        hist=[0]*129;count=0
        for positions in ctx.values():
            for ii,a in enumerate(positions):
                for bb in positions[ii+1:]:
                    if s[a]==s[bb]:continue
                    count+=1;k=1
                    while k<128 and s[a+k]!=s[bb+k]:k+=1
                    hist[k]+=1
        if z==0:assert hist==b['histogram']
        # Replay the C++ consumer on exact excerpts without new corpus access.
        stem=GEN/f'audit_book{b["book"]}';small=stem.with_suffix('.bin');small.write_bytes(s)
        dst=stem.with_suffix('.json')
        import subprocess
        subprocess.run([str(GEN/'natural490'),str(small),str(dst)],check=True)
        cpp=json.loads(dst.read_text());assert cpp['histogram']==hist and cpp['eligible_fork_pairs']==count
        records.append(dict(book=b['book'],characters=len(s),fork_pairs=count,full_book=z==0,exact_match=True))
    return records
def main():
    # This can be run later as a deterministic read-only validation without
    # reopening the historical research clock or generating replacement groups.
    frozen=read('FREEZE.json');checked=[]
    for pp in frozen['code_pins']+frozen['dependency_pins']:
        assert pin(pp['path'])==pp;checked.append(pp['path'])
    for b in read('NATURAL_K.json')['books']:assert pin(b['pin']['path'])==b['pin']
    seal=read('PILOT_SEAL.json')
    for pp in seal.values():assert pin(pp['path'])==pp
    rows=read('PILOT_ROWS.json');characters=0
    for row in rows:
        assert pin(row['forecast_seal']['path'])==row['forecast_seal']
        pp=row['packet_pin'];assert pin(pp['path'])==pp;p=json.loads(Path(pp['path']).read_text())
        assert direct_counter(p['S'])==row['counts']
        for S,pt in zip(p['S'],p['pt']):
            assert inverse_decode(p['key'],S)==pt;characters+=len(pt)
    aggregate=read('PILOT_AGGREGATE.json');rebuilt={}
    for name,cell in aggregate['cells'].items():
        family,law=name.split('_');rs=[x for x in rows if x['family']==family and x['law']==law]
        z=rates(rs);z['bootstrap']=bootstrap(rs)
        for k,v in z.items():assert v==cell[k],(name,k)
        rebuilt[name]=z
    qa=GEN/'empty_rebuild';qa.mkdir(exist_ok=True)
    report=json.dumps(rebuilt,indent=2,allow_nan=False)+'\n';(qa/'aggregate.json').write_text(report)
    assert json.loads((qa/'aggregate.json').read_text())==rebuilt
    # Retain full historical checkpoints in ignored storage; leave compact links.
    for name in ('PILOT_CHECKPOINT.json','NATURAL_K_CHECKPOINT.json'):
        old=OUT/name
        if old.exists() and 'archived_checkpoint' not in json.loads(old.read_text()):
            new=GEN/name;new.write_bytes(old.read_bytes());save(name,dict(archived_checkpoint=pin(new),status='COMPLETE; final compact receipts authoritative'))
    save('FINAL_AUDIT.json',dict(status='PASS',frozen_files_unchanged=len(checked),all9_original_corpus_pins_unchanged=True,synthetic_groups=len(rows),independent_counter_groups=len(rows),independent_inverse_decoded_characters=characters,aggregate_and_bootstrap_rebuild=True,empty_output_rebuild=pin(qa/'aggregate.json'),natural_independent_recount=natural_recount(),scientific_reruns=0,new_draws=0,parameters_changed=0,theory_repairs=0))
    print(json.dumps({k:v for k,v in read('FINAL_AUDIT.json').items() if k!='natural_independent_recount'},indent=2))
if __name__=='__main__':main()
