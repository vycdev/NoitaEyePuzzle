"""Conditional seal-first puzzle-key review; never calls the puzzle solved."""
from tp1078_common import *
import itertools
def score(pt):
    meta=read(ROOT/'results/m69run_1064_20261105/HIT_PROTOCOL1064.json')
    for x in meta['files']:assert sha(ROOT/x['path'])==x['sha256']
    assert sha(ROOT/'results/m69run_1064_20261105/generated/a27v3/READABILITY_FREEZE.json')==meta['rule_sha256']
    source=ROOT/'scripts/a27_speed946_v3collect.py';assert sha(source)==meta['independent_scorer_sha256']
    nodes=[n for n in ast.parse(source.read_text()).body if isinstance(n,(ast.ClassDef,ast.FunctionDef))];tree=ast.Module(body=nodes,type_ignores=[]);count=0
    for n in ast.walk(tree):
        if isinstance(n,ast.Constant)and n.value=='results/a27_speed_20261102':n.value='results/m69run_1064_20261105/generated/a27v3';count+=1
    assert count==1;ns=dict(collections=collections,math=math,read=read,L=L);exec(compile(ast.fix_missing_locations(tree),'frozenA27v3_storage_only1078','exec'),ns)
    m=ns['Readability'](ROOT);f=m.features(pt);return dict(features=f,accepts=m.accepts(f),solved=False)
def main():
    clock('stage4_before');seals=[R/n for n in ['CANDIDATE_SEAL1078.json','CANDIDATE_CENSUS_SEAL1078.json']if(R/n).exists()]
    assert seals
    commit=checkpoint('step1078 seal emitted puzzle key before independent scoring',[str(p.relative_to(ROOT))for p in seals]+[str((R/'CLOCK1078.jsonl').relative_to(ROOT))])
    write(R/'CANDIDATE_PUSH1078.json',dict(commit=commit,before_independent_score=True,seals=[pin(p)for p in seals]));graded=[]
    if(R/'CANDIDATE_SEAL1078.json').exists():
        z=read(R/'CANDIDATE_SEAL1078.json');result=read(ROOT/z['result']['path']);plan={j['name']:j for j in read(G/'PLAN1078.json')}
        assert sha(ROOT/'scripts/m72_1002_physical.py')==sha(TAIL/'generated/tail_package/physical.py')
        physical=definitions(ROOT/'scripts/m72_1002_physical.py',{'physical_key','encrypt','decode'})
        from m69r1059_tail_admission import validate_packet
        environment()
        for h in result['emitted_keys_and_texts']:
            j=plan[h['call']];packet=validate_packet(j['raw_input'],27);pt=h['text'];assert sorted(h['q'])==list(range(83))and sum(map(len,pt))==1027
            assert physical['encrypt']('M61_A4',h['w'],h['q'],pt,27)==packet['ct'];assert physical['decode']('M61_A4',h['w'],h['q'],packet['ct'],27)==pt
            graded.append(dict(source='tail_pilot',call=h['call'],kind=j['kind'],phase=j['phase'],rank=j['rank'],w=h['w'],q=h['q'],all1027_reencrypted=True,text=[''.join(ABC[a]for a in b)for b in pt],a27v3=score(pt),solved=False))
    if(R/'CANDIDATE_CENSUS_SEAL1078.json').exists():
        z=read(R/'CANDIDATE_CENSUS_SEAL1078.json');ct=read(G/'inputs/EYE_INPUT1078.json')['ciphertext'];V=definitions(ROOT/'scripts/m69c_989_reference.py',{'Rand','ordering','tables','codec'},dict(itertools=itertools))
        for seed in z['hits']:
            pt=V['codec'](8,seed,ct,True);assert pt is not None and sum(map(len,pt))==1027 and V['codec'](8,seed,pt)==ct
            graded.append(dict(source='M69-09',seed=seed,all1027_reencrypted=True,text=[''.join(ABC[a]for a in b)for b in pt],a27v3=score(pt),solved=False))
    decoy=read(R/'PRICE1078.json')if(R/'PRICE1078.json').exists()else None
    write(R/'HIT_REVIEW1078.json',dict(status='LEGAL_PUZZLE_KEY_REVIEW',rows=graded,pre_score_seal_commit=commit,matched_decoy_comparison=decoy['classes']if decoy else'Compute after stopped shard recount; no further search.',readable_claim='Review verbatim text and frozenA27v3; acceptance alone is not solved.',solved=False));clock('stage4_checkpoint',keys=len(graded))
if __name__=='__main__':main()
