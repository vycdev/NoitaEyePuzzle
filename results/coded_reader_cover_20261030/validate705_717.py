"""Task-local fixed adapter; reads the sealed 705 cohort without changing it."""
from common717 import *
sys.path.insert(0,str(OLD))
import analysis705 as A
sys.path.insert(0,str(OLD/'reused611'))
from second599 import verify
import audit611 as AUD
def main():
    clock('stage1_validation_before');rs=list(rows(OLD/'generated/main_rows.jsonl'));rb={(r['id'],r['trial']):r for r in rs}
    jobs=load(OLD/'generated/main_jobs.json');ts=list(dict.fromkeys(q['trial'] for q in jobs))[:16];replayids=ts[:8];samples=[];original_replay=[];parent=None
    chars=codechars=nulls=0;terminal=collections.Counter();slow=[]
    for p in rows(OLD/'generated/main_packets.jsonl'):
        if p['trial'] in ts:samples.append(p)
        if p['trial'] in replayids:original_replay.append(p)
        if p['control']:
            assert parent['id']==p['parent_id'] and parent['trial']==p['trial'];A.T.S.null_verify(p,parent);nulls+=1;continue
        parent=p;chars+=verify(p)
        if 'code' not in p:continue
        table=p['code']['table'];inv={tuple(v):a for a,v in enumerate(table)};prefixes={tuple(v[:j]) for v in table for j in range(len(v))}
        for digits,frame in zip(p['pt'],p['frames']):
            letters=[];buf=[]
            for d in digits:
                buf.append(d)
                if tuple(buf) in inv:letters.append(inv[tuple(buf)]);buf=[]
                else:assert tuple(buf) in prefixes
            assert letters==frame['letters'] and buf==frame['terminal_prefix'];assert [d for a in letters for d in table[a]]+buf==digits;codechars+=len(digits);terminal[len(buf)]+=1
    clock('stage1_physical_checkpoint')
    assert collections.Counter(rb['K0',t]['language'] for t in ts)=={'en':8,'fi':8}
    for p in samples:
        H=AUD.slow_detect(p['S']);assert H==p['H'],('slow detector',p['id'],p['trial'])
        r=rb[p['id'],p['trial']];hit,opp=AUD.slow_lags(p['S']);assert hit==r['lag_counts'] and opp==r['opportunities']
        out=A.RED.independent(p['S'],H) # repaired: use its actual default opening, never a counter module
        for f in ('R','J','M','b','C6'):
            assert math.isclose(r[f],out[f],rel_tol=1e-10,abs_tol=1e-8),(f,r[f],out[f])
        fl=AUD.slow_floors(p['S'],H)
        for f in ('passages','extras','max_offsets','closures','closure_status','noncommuting','triangle_agreements','triangle_failures','hits','joint'):
            assert fl[f]==r[f],(p['id'],p['trial'],f,fl[f],r[f])
        assert sum(x==y for s in p['S'] for x,y in zip(s,s[1:]))==r['doubles']==0
        assert r['S2']==sum(hit[:32]);assert r['group_corner']==(fl['joint'] and 45<=r['S2']<=95 and sum(hit[:4])<=6 and sum(hit[4:8])>=8)
        slow.append(dict(trial=p['trial'],id=p['id'],language=p['language'],passages=len(H),R=r['R'],J=r['J'],M=r['M'],floors=fl))
    clock('stage1_slow_checkpoint')
    save('generated/705_replay_jobs.json',[q for q in jobs if q['trial'] in replayids]);node('replay705_717.cjs',G/'705_replay_jobs.json',G/'705_replay_packets.jsonl',old=True,timeout=clock('stage1_regenerate_before'))
    replayed=list(rows(G/'705_replay_packets.jsonl'));assert replayed==original_replay
    empty=G/'705_empty_rebuild';empty.mkdir(exist_ok=False)
    z=A.aggregate(rs);v=A.finalize(rs,['P5'],'UNPOWERED_COHORT')
    save('MAIN_SUMMARY.json',z,empty);(empty/'MAIN_TABLE.md').write_text(A.table(z));save('MAIN_VERDICTS.json',v,empty);(empty/'MAIN_VERDICTS.md').write_text(A.verdict_md(v))
    for p in empty.iterdir():assert p.read_bytes()==(OLD/p.name).read_bytes(),p.name
    save('STAGE1_VALIDATION.json',dict(status='PASS',historical_label='FAILED_CONTROL unchanged',main_original_characters=chars,code_roundtrip_ticks=codechars,nulls=nulls,terminal_prefix_lengths=dict(terminal),slow_distinct_ids=ts,slow_balance=dict(en=8,fi=8),slow_packets=slow,regenerated_ids=replayids,regenerated_packets=len(replayed),full_packet_identity=True,canonical_rebuild=[p.name for p in sorted(empty.iterdir())],adapter_fix='RED.independent(S,H), whose opening default is the pinned OPEN tuple; this task does not alter705.'))
    clock('stage1_validation_checkpoint')
if __name__=='__main__':
    try:main()
    except AssertionError as e:
        save('FACTORY_FAULT.json',dict(status='FACTORY_FAULT',disagreement=repr(e)));raise
