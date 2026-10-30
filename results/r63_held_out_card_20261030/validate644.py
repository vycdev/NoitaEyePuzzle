"""Independent physical and null checks, slow card recount, empty table rebuild."""
from study644 import *
import audit611 as A

def null_check(p,parent):
    perm=p['null_receipt']['P'];assert sorted(perm)==list(range(83))
    for i,(a,b) in enumerate(zip(p['S'],parent['S'])):
        assert collections.Counter(a)==collections.Counter(b)
        end=0
        for j,c in enumerate(parent['S']):
            if i==j:continue
            n=0
            while n<min(len(b),len(c)) and b[n]==c[n]:n+=1
            end=max(end,n)
        assert a[:end+1]==b[:end+1]
        assert all(a[t]!=a[t-1] for t in range(1,len(a)))
    for h in parent['H']:
        for body,start in ((h['i'],h['start']),(h['j'],h['other_start'])):
            for t in range(start,start+h['length']):assert p['S'][body][t]==perm[parent['S'][body][t]]

def run():
    clock('validation_before');t0=time.monotonic();rs=list(rows(G/'main/rows.jsonl'));by={(r['id'],r['trial']):r for r in rs};counts=collections.Counter();chars=0;physical=collections.Counter();nulls=0;sample=[];parent={};trial=None;replay_ids=[];kept=[]
    for p in rows(G/'main/packets.jsonl'):
        if p['trial']!=trial:parent={};trial=p['trial']
        r=by[p['id'],p['trial']]
        if p['control']:
            null_check(p,parent[p['parent_id']]);nulls+=1
        else:
            parent[p['id']]=p
            do=(p['id']=='R_6_3' and r['group_corner']) or counts[p['id'],p['language']]<2
            if do:chars+=verify(p);physical[p['id']]+=1
            counts[p['id'],p['language']]+=1
        if len(sample)<16:sample.append(p)
        if len(replay_ids)<8 and p['trial'] not in replay_ids:replay_ids.append(p['trial'])
        if p['trial'] in replay_ids:kept.append(p)
    assert physical['R_6_3']>=sum(r['id']=='R_6_3' and r['group_corner'] for r in rs)
    clock('physical_and_null_checkpoint')
    audits=[]
    for i,p in enumerate(sample):
        H=A.slow_detect(p['S']);assert H==p['H'];slow=A.slow_floors(p['S'],H);saved=by[p['id'],p['trial']]
        for f,v in slow.items():assert saved[f]==v,(p['id'],f,saved[f],v)
        independent_h=independent(p['S'],H);compare(saved,independent_h)
        for name,(lo,hi) in zip(T.BINS,((0,4),(4,8),(8,16),(16,32),(32,64))):assert saved['occupancy_'+name]==sum(independent_h['lag_counts'][lo:hi])/sum(independent_h['opportunities'][lo:hi])
        audits.append({'id':p['id'],'trial':p['trial'],'passages':len(H),'H_and_floors':'PASS'});clock('slow_block_'+str(i+1))
    # Replay eight complete paired source groups from original seeds, four/language.
    jobs=[q for q in load(G/'main/jobs.json') if q['trial'] in replay_ids]
    g,seconds=worker('seed_replay',jobs);actual=list(rows(g/'packets.jsonl'));assert actual==kept
    for p in actual:
        r=score(p,True);assert r==by[p['id'],p['trial']]
    clock('seed_replay_checkpoint')
    empty=G/'empty_rebuild';empty.mkdir(exist_ok=False);z=summary_write(list(rows(G/'main/rows.jsonl')),empty);rebuilt=[]
    for p in sorted(empty.iterdir()):
        src=D/p.name
        if p.suffix=='.json':assert load(p)==load(src)
        else:assert p.read_bytes()==src.read_bytes()
        rebuilt.append(p.name)
    v=finalizer(load(D/'PLACEMENT_INPUTS.json'));assert v==load(D/'VERDICT.json');assert final_markdown(v)==(D/'VERDICT.md').read_text();save('VERDICT.json',v,empty);(empty/'VERDICT.md').write_text(final_markdown(v))
    # Confirm the saved finalizer branch fixtures still use the same renderer.
    for case in load(D/'FINALIZER_CONTROLS.json'):
        status=case['expected'] if case['expected'] in ('FAILED_CONTROL','UNPOWERED') else None
        inp={s:{'R':{'p':case['pR'],'outliers':{}},'K':{'p':case['pK'],'outliers':{}},'status':status} for s in ('all','en','fi')};vv=finalizer(inp);assert final_markdown(vv)==case['rendered']
    save('VALIDATION.json',{'status':'PASS','R6_corner_originals_required':sum(r['id']=='R_6_3' and r['group_corner'] for r in rs),'independent_physical_originals':dict(physical),'independent_physical_characters':chars,'all_nulls_checked':nulls,'null_checks':['independent histograms','all pair opening lengths and divergence symbol','protected passage permutation','no adjacent doubles'],'sample_policy':'AllR6d3 corners plus firsttwoEN/twoFI of every original arm; nulls are randomized controls, not claimed legal under their parent key.','slow_whole_blocks':audits,'seed_replay_groups':replay_ids,'seed_replay_packets':len(actual),'seed_replay_seconds':seconds,'empty_tables_rebuilt':rebuilt+['VERDICT.json','VERDICT.md'],'canonical_json_equality':True,'all_branch_renderer_replayed':True,'seconds':time.monotonic()-t0})
    clock('validation_checkpoint')

if __name__=='__main__':run()
