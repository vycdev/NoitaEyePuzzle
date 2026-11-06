"""Exhaustive crib-conditioned puzzle controls, before any fresh pilot."""
from cs1122_solver import *
def compact(r):return {k:v for k,v in r.items() if k not in ['keys','profile']}
def allkeys(m,ct,crib=None):
    out=set()
    for deck in itertools.permutations(range(m['n'])):
        for h in itertools.product(range(m['K']),repeat=m['A']):
            pt=decode(m,ct,deck,h)
            if pt is not None and (crib is None or all(row[:len(c)]==c for row,c in zip(pt,crib))):out.add((tuple(inverse(deck)),h))
    return out
def text_for(m,ct,k):return decode(m,ct,[k[0].index(s) for s in range(m['n'])],k[1])
def main():
    clock('stage1_controls_before');old=read(ROOT/'results/kshare_1116_20261106/CONTROLS1116.json');old19=read(ROOT/'results/kshare2_1119_20261106/CONTROLS1119.json')
    write(R/'CONTROL_FREEZE1122.json',dict(soundness=pin(R/'SOUNDNESS1122.md'),engine=pin(ROOT/'scripts/cs1122_native.cpp'),binary=pin(G/'cribshare'),controls=pin(Path(__file__)),Eye_reads=0))
    reduced=[]
    for row,ref in zip(old['reduced'],old19['reduced']):
        i=row['case'];m=row['model'];ct=row['packet'];unconstrained=allkeys(m,ct)
        if unconstrained:pt=text_for(m,ct,min(unconstrained));crib=[r[:1+i%3] for r in pt]
        else:crib=[[0]*min(2,len(r)) for r in ct]
        expected=allkeys(m,ct,crib)
        r=run(m,ct,f'control{i}',cap=1000000,allkeys=True,crib=crib);off=run(m,ct,f'off{i}',cap=1000000,allkeys=True)
        assert r['status']!='CAPPED' and expand(m,r,ct)==expected,('CRIB',i)
        assert off['status']!='CAPPED' and expand(m,off,ct)==unconstrained and off['nodes']==ref['on']['nodes'],('OFF',i,off['nodes'],ref['on']['nodes'])
        reduced.append(dict(case=i,model=m,packet=ct,crib=crib,keys=len(expected),unconstrained_keys=len(unconstrained),result=compact(r),crib_off=compact(off),nodes1119=ref['on']['nodes']))
    supplied=[]
    for i,row in enumerate(old['supplied_key']):
        a=read(ROOT/row['artifact']['path']);crib=[r[:n] for r,n in zip(a['plaintext'],[24,24,24,5,9,5,20,20,20])]
        r=run(a['model'],a['ciphertext'],f'full{i}',naming=inverse(a['naming']),h=a['h'],allkeys=True,crib=crib)
        assert r['status']=='COMPLETE' and r['complete_key_count']==1 and decode(a['model'],a['ciphertext'],a['naming'],a['h'])==a['plaintext']
        supplied.append(dict(case=i,characters=sum(map(len,a['plaintext'])),result=compact(r),fixture=row['artifact']))
    faults=copy.deepcopy(read(ROOT/'results/kshare_1116_20261106/FAULT_PREMISES1116.json')['faults'][:3])
    for f in faults:f['crib']=None;assert not allkeys(f['model'],f['packet'])
    # Independent enumeration finds a wrong crib that has no agreeing key on a
    # packet that has real keys. Preserve its same-reset-letter premise.
    found=None
    for row in old['reduced']:
        m=row['model'];ct=row['packet'];keys=allkeys(m,ct)
        if not keys:continue
        pt=text_for(m,ct,min(keys));base=[r[:min(3,len(r))] for r in pt]
        for b,r in enumerate(base):
            for t in range(1,len(r)):
                for a in range(m['A']):
                    if a==r[t]:continue
                    crib=copy.deepcopy(base);crib[b][t]=a
                    if not allkeys(m,ct,crib):found=dict(kind='independently_impossible_wrong_crib',model=m,packet=ct,crib=crib,unconstrained_keys=len(keys),changed=[b,t,r[t],a]);break
                if found:break
            if found:break
        if found:break
    assert found;faults.append(found)
    write(R/'FAULT_PREMISES1122.json',dict(independently_proved_before_fault_solver_calls=True,faults=faults))
    fr=[]
    for i,f in enumerate(faults):
        r=run(f['model'],f['packet'],f'fault{i}',allkeys=True,crib=f['crib']);assert r['status']=='EMPTY';fr.append(compact(r))
    write(R/'CONTROLS1122.json',dict(status='PASS',reduced=reduced,supplied_key=supplied,faults=fr,reduced_exact=12,crib_off_nodes1119_equal=12,supplied_key_exact=4,faults_rejected=4,failed_controls=0))
    clock('stage1_controls_complete',reduced=12,crib_off=12,supplied=4,faults=4)
    checkpoint('stage1 sound crib constraints exhaustive controls and inherited off counts')
if __name__=='__main__':
    try:main()
    except Exception as ex:write(R/'FAILED_CONTROL1122.json',dict(status='FAILED_CONTROL',error=repr(ex)));raise
