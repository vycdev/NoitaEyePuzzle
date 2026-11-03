"""Sealed whole-plaintext structured-action power pilot, serial execution."""
from sact970_model import *

def main():
    start=boundary('stage2_start');tic=time.monotonic();rows=read(D/'PILOT_INPUTS.json')
    freeze=read(D/'SOLVER_FREEZE.json')
    assert pin(G/'solver')['sha256']==freeze['binary']['sha256']
    for row in rows:
        tag=row['tag'];inp=ROOT/row['input']['path']
        assert pin(inp)==row['input']
        cap=180 if row['kind']=='plant' else 30
        assert time.monotonic()-tic+cap+30<2400,'stage2 aggregate ceiling'
        result=run_native(tag,inp,cap)
        print(tag,result['status'],flush=True)
    # All 20 calls are sealed before any answer or recovered text is graded.
    checked=[];families=[]
    for row in rows:
        tag=row['tag'];out=G/'outputs'/f'{tag}.json';seal=read(out.with_suffix('.SEAL.json'))
        assert pin(out)==seal['output'] and pin(ROOT/row['input']['path'])==seal['input']
        result=read(out);valid=False;correct=None
        if result.get('key'):
            key=result['key'];legal(key);family_legal(row['family'],key)
            answer=read(ROOT/row['answer']['path']);pt=answer['source']['pt'];p=read(ROOT/row['packet']['path'])
            assert encrypt(key,pt)==p['cipher'];decoded=decode(key,p['cipher']);assert decoded==pt
            valid=True;correct=sum(a==b for x,y in zip(pt,decoded) for a,b in zip(x,y))
        checked.append(dict(tag=tag,family=row['family'],kind=row['kind'],status=result['status'],seconds=result['seconds'],nodes=result['nodes'],
            leaves=result['leaves'],key_returned=bool(result.get('key')),exact_reencrypt=valid,correct=correct,output=pin(out),seal=pin(out.with_suffix('.SEAL.json'))))
    for fam,name in enumerate(NAMES):
        rr=[r for r in checked if r['family']==fam]
        pp=[r for r in rr if r['kind']=='plant'];nn=[r for r in rr if r['kind']!='plant']
        failed=any(r['key_returned'] for r in nn) or any(r['status']=='UNSAT' for r in pp)
        label='FAILED_CONTROL' if failed else 'FAMILY_SOLVES' if all(r['exact_reencrypt'] for r in pp) else 'FAMILY_WALL'
        families.append(dict(family=fam,name=name,label=label,plants_solved=sum(r['exact_reencrypt'] for r in pp),plants=2,null_keys=sum(r['key_returned'] for r in nn),Lstar='DEFERRED',
           bits=read(D/'ACTION_FAMILIES.json')['families'][fam]['fixed_length_action_bits']))
    label='SOME_FAMILY_SOLVES' if any(f['label']=='FAMILY_SOLVES' for f in families) else 'NO_FAMILY_SOLVES'
    write(D/'PILOT_RESULTS.json',dict(label=label,families=families,rows=checked,all_outputs_sealed_before_grade=True,
      interpretation='A capped search is UNKNOWN. Failure measures the unknown reader/label/family-key search together; it does not identify or exclude the cipher.'))
    write(D/'STAGE2.json',dict(label=label,checkpoint=boundary('stage2_complete')))
    print(label,flush=True)

if __name__=='__main__':main()
