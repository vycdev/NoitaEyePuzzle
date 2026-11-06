"""Exhaustive and inherited synthetic controls; stop on any mismatch."""
from ks1119_solver import *
def allkeys(m,ct):
    return {(tuple(inverse(deck)),h) for deck in itertools.permutations(range(m['n'])) for h in itertools.product(range(m['K']),repeat=m['A']) if decode(m,ct,deck,h) is not None}
def compact(r):return {k:v for k,v in r.items()if k not in ['keys','profile']}
def main():
    clock('stage1_controls_before');build();prior=ROOT/'results/kshare_1116_20261106';old=read(prior/'CONTROLS1116.json')
    write(R/'CONTROL_FREEZE1119.json',dict(soundness=pin(R/'SOUNDNESS1119.md'),engine=pin(ROOT/'scripts/ks1119_native.cpp'),binary=pin(G/'kshare2'),controls=pin(Path(__file__)),Eye_reads=0))
    rows=[]
    for row in old['reduced']:
        i=row['case'];m=row['model'];ct=row['packet'];expected=allkeys(m,ct)
        on=run(m,ct,f'control{i}',seconds=30,cap=1000000,allkeys=True)
        off=run(m,ct,f'control_off{i}',seconds=30,cap=1000000,allkeys=True,learning=0)
        assert on['status']!='CAPPED'and expand(m,on,ct)==expected
        assert off['status']!='CAPPED'and expand(m,off,ct)==expected
        assert off['nodes']==row['result']['nodes'],('NODE_MISMATCH',i,off['nodes'],row['result']['nodes'])
        # Exact existential window verdicts compared to enumeration on tiny prefixes.
        wct=[r[:2+i%3]for r in ct];wr=run(m,wct,f'window_control{i}',seconds=30,stopfirst=True)
        assert (wr['status']=='SAT')==bool(allkeys(m,wct)) and wr['status']!='CAPPED'
        rows.append(dict(case=i,keys=len(expected),nodes1116=row['result']['nodes'],on=compact(on),off=compact(off),window=compact(wr)))
    supplied=[]
    for i,row in enumerate(old['supplied_key']):
        a=read(ROOT/row['artifact']['path']);r=run(a['model'],a['ciphertext'],f'full{i}',naming=inverse(a['naming']),h=a['h'],allkeys=True)
        assert r['status']=='COMPLETE' and r['complete_key_count']==1
        assert decode(a['model'],a['ciphertext'],a['naming'],a['h'])==a['plaintext']
        supplied.append(dict(case=i,characters=sum(map(len,a['plaintext'])),result=compact(r),fixture=row['artifact']))
    faults=read(prior/'FAULT_PREMISES1116.json')['faults']
    for f in faults:
        assert not allkeys(f['model'],f['packet'])
        if f['kind']=='different_body_maps_only':
            w=f['per_body_witness'];assert w['h'][0]!=w['h'][1]
            assert [encrypt(f['model'],[pt],w['naming'],hh)[0]for pt,hh in zip(w['plaintext'],w['h'])]==f['packet']
    write(R/'FAULT_PREMISES1119.json',dict(proved_independently_before_solver_calls=True,faults=faults))
    fr=[]
    for i,f in enumerate(faults):
        r=run(f['model'],f['packet'],f'fault{i}',allkeys=True);assert r['status']=='EMPTY';fr.append(compact(r))
    inherited=[];seal=read(prior/'PILOT_OUTPUT_SEAL1116.json')
    for row in seal['rows']:
        if row['result']['status']=='CAPPED':continue
        inp=ROOT/row['result']['input']['path'];out=G/'inherited'/inp.with_suffix('.json').name;out.parent.mkdir(parents=True,exist_ok=True)
        subprocess.run([str(G/'kshare2'),str(inp),str(out)],check=True);new=read(out);oldresult=read(ROOT/row['result']['output']['path'])
        assert new['status']==oldresult['status'] and new['complete_key_count']==oldresult['complete_key_count'] and new['keys']==oldresult['keys']
        inherited.append(dict(kind=row['kind'],case=row['case'],uid=row['uid'],result=compact(new),output=pin(out)))
    assert len(inherited)==16
    write(R/'CONTROLS1119.json',dict(status='PASS',reduced=rows,supplied_key=supplied,proved_faults=fr,inherited_complete=inherited,reduced_exact=12,window_exact=12,supplied_key_exact=4,faults_rejected=4,inherited_sets_equal=16,learning_off_node_counts_equal=12,failed_controls=0))
    clock('stage1_controls_complete',reduced=12,inherited=16,supplied=4,faults=4,learning_off_nodes=12)
if __name__=='__main__':
    try:main()
    except Exception as ex:
        write(R/'FAILED_CONTROL1119.json',dict(status='FAILED_CONTROL',error=repr(ex)));raise
