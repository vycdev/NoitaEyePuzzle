from ec1267_model import *
import base64
from pysat.card import CardEnc

def compact(out):return {k:v for k,v in out.items() if k not in ('cut_supports','cells')}
def proof(inst,out,tag):
    """Second cardinality encoding plus independent flood-fill support replay."""
    clock('stage1_proof_before',tag=tag,cuts=len(out['cut_supports']))
    clauses=[];supports=[];replayed=0
    for core in out['cut_supports']:
        ww=[dict(id=k,i=inst.atoms[a]['left'][0],s=inst.atoms[a]['left'][1],j=inst.atoms[a]['right'][0],t=inst.atoms[a]['right'][1],n=1) for k,a in enumerate(core)]
        assert not independent(inst.ct,ww,inst.base,n=inst.n)['survives'],'INDEPENDENT_SUPPORT_REPLAY_FAILED'
        clauses.append(sorted({inst.ci[inst.atoms[a][side]]+1 for a in core for side in ('left','right')}));replayed+=1
        bit=sum(1<<a for a in core);supports.append(base64.b64encode(bit.to_bytes((len(inst.atoms)+7)//8,'little')).decode())
    enc=CardEnc.atmost(list(range(1,len(inst.cells)+1)),bound=out['minimum']-1,top_id=len(inst.cells),encoding=1)
    with Minisat22(bootstrap_with=clauses+enc.clauses) as sat:assert not sat.solve(),'LOWER_PROOF_FAILED'
    # Complete enumeration certified by independently blocking every optimum.
    enum='CAPPED'
    if out['enumeration']=='COMPLETE':
        enc=CardEnc.atmost(list(range(1,len(inst.cells)+1)),bound=out['minimum'],top_id=len(inst.cells),encoding=1)
        blocked=[[-inst.ci[tuple(c)]-1 for c in cells] for cells in out['optimal_sets']]
        with Minisat22(bootstrap_with=clauses+enc.clauses+blocked) as sat:assert not sat.solve(),'ENUMERATION_PROOF_FAILED'
        enum='COMPLETE'
    dump('PROOF_'+tag,dict(minimum=out['minimum'],UNSAT_at=out['minimum']-1,second_encoding='sequential counter',independent_support_replays=replayed,enumeration=enum,blocked_optima=len(out['optimal_sets']),atoms=len(inst.atoms),cells=inst.cells,support_encoding='base64 little-endian atom bitset; order is windows then offsets',support_bitsets=supports))
    clock('stage1_proof_complete',tag=tag,minimum=out['minimum'],enumeration=enum)
def run():
    assert read(R/'STAGE0.json')['all_passed'] and read(R/'TINY_CONTROLS.json')['all_passed'] and read(R/'PLANT_CONTROLS.json')['all_passed']
    clock('stage1_eye_before');ws,contract=geometry();rows=[]
    for tag,upper in (('S3',3),('U',4)):
        clock('stage1_eye_selection_before',tag=tag)
        inst=Instance(eye(),ws[:18 if tag=='S3' else 29],contract[tag]['background'])
        out=inst.solve(cap=1200,enumerate_cap=5000,known_upper=upper,save=G/f'eye_{tag}.json')
        dump('EYE_'+tag,compact(out));rows.append(dict(tag=tag,status=out['status'],minimum=out['minimum'],enumeration=out['enumeration'],optima=len(out['optimal_sets']),seconds=out['seconds']))
        clock('stage1_eye_selection_complete',**rows[-1])
        if out['minimum'] is not None:proof(inst,out,tag)
    dump('STAGE1',dict(rows=rows));clock('stage1_complete',rows=rows)
if __name__=='__main__':run()
