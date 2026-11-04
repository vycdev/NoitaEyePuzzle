"""Stronger1017 mask law, same959kernel/seeds, before power qualification."""
from wm1021_common import *
import ctypes as C
def main():
    # First restore the exact accounting prefix after the old queue exited.
    stop=read(R/'QUEUE_STOP1021.json');rows=[json.loads(s)for s in(G/'calls1021.jsonl').read_text().splitlines()]
    current=[r for r in rows if r['tag']in stop['active_tags']]
    assert len(current)==len(stop['active_tags'])
    overlaps=stop['saved_overlap'][:]
    if len(current)==2:overlaps.append(min(r['wall_seconds']for r in current))
    elif len(current)==1:overlaps.append(60.0) # Conservative full-cap charge for an already-completed short batch companion.
    write(G/'overlap.json',overlaps)
    clock('stage2_strong_nulls_before')
    from wm1021_nulls import independent_blocks,masks,arr,library,pattern
    plans=read(R/'PILOT_INPUT_SEAL1021.json')['plants'];certs=[];changed=[]
    archive=G/'weak959_nulls';archive.mkdir(exist_ok=True)
    for item in plans:
        parent=read(G/'inputs'/(item['tag']+'.json'));p=G/'inputs'/(item['tag']+'_null.json');old=read(p)
        (archive/p.name).write_bytes(p.read_bytes());ct=parent['ciphertext']
        seed=old['seed'] # Packet seed is the parent seed; null seed is separately frozen below.
        j=read(R/'DESIGNS1021.json')['selected_pilots'].index(item['design']);i=int(item['tag'][-1]);seed=1021200000+1000*j+i
        hits=independent_blocks(ct);mask,fixed=masks(ct,hits,PAIRS)
        for b in [0,1]:fixed[OFF[b]:OFF[b]+L[b]]=[1]*L[b]
        out=arr([0]*1027);perm=arr([0]*83);info=arr([0]*11)
        rc=library().null759(arr(sum(ct,[])),arr(mask),arr(fixed),arr(OFF),arr(L),seed,out,perm,info)
        assert rc==0,(item['tag'],rc)
        null=[list(out[o:o+n])for o,n in zip(OFF,L)];flat=sum(ct,[]);nf=sum(null,[])
        checks=dict(histograms=all(collections.Counter(a)==collections.Counter(b)for a,b in zip(ct,null)),
            no_doubles=all(a!=b for row in null for a,b in zip(row,row[1:])),labels=set(nf)==set(range(83)),
            both_bodies_fixed=null[:2]==ct[:2],fixed=all(not x or flat[t]==nf[t]for t,x in enumerate(fixed)),
            common_permutation=sorted(perm)==list(range(83))and all(not x or nf[t]==perm[flat[t]]for t,x in enumerate(mask)),
            all18=all(pattern(null[b][s:s+n])==pattern(null[c][t:t+n])for b,s,c,t,n in PAIRS),
            detected=all(pattern(null[h['i']][h['s']:h['t']])==pattern(null[h['j']][h['u']:h['v']])for h in hits),
            changed=sum(a!=b for a,b in zip(flat,nf))>=30)
        validate_framing(null);assert all(checks.values()),(item['tag'],checks)
        cert=dict(tag=item['tag']+'_masknull',seed=seed,checks=checks,changed=sum(a!=b for a,b in zip(flat,nf)),
            parent_sha256=digest(ct),null_sha256=digest(null),mask_sha256=digest(mask),fixed_sha256=digest(fixed),
            permutation=list(perm),info=list(info),detected_spans=len(hits),source='1017 stronger mask around unchanged959/904/759kernel')
        write(p,dict(parent,ciphertext=null,kind='null',null_seed=seed))
        changed.append(dict(tag=item['tag'],old_sha256=digest(old['ciphertext']),new_sha256=digest(null)))
        certs.append(cert)
    write(G/'weak959_certificates.json',read(R/'PILOT_NULL_CERTIFICATES1021.json'))
    write(R/'PILOT_NULL_CERTIFICATES1021.json',certs)
    write(R/'NULL_CORRECTION1021.json',dict(before_owner_gate=True,qualified_pilot_outputs_not_yet_sealed=True,
        reason='Standard959mask does not preserve all49E1/W1rejoin positions. All16weaker packets preserved; no matched-null credit. Four strong nulls per design use identical fixed seeds, plus both full E1/W1bodies fixed as1017.',
        weak_calls=[dict(tag=r['tag'],sha256=r['output_sha256'],status=r['status'])for r in rows if r['tag'].endswith('_null')and r['tag'].startswith('REV_p')],
        no_native_call_repeated=True,accounting_prefix=overlaps,changes=changed))
    clock('stage2_strong_nulls_checkpoint',nulls=len(certs))
if __name__=='__main__':main()
