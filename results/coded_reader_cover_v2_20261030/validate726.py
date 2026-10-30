"""Rehearsed production adapter: all originals,16 blocks,8 seed replays,empty rebuild."""
from common726 import *
import analysis726 as A
sys.path.insert(0,str(D/'reused705/reused611'))
from second599 import verify
import audit611 as AUD
def coverage_independent(k):
    U=k['actions'];read=k['read'];n=len(k['deck']);out=[]
    for L in range(1,5):
        Q=set()
        for j in range(L):
            for w in itertools.product(range(len(read)),repeat=j):
                for r in read:
                    x=r
                    for a in reversed(w):x=U[a][x]
                    Q.add(x)
        counts=[sum(U[a][x]!=U[b][x] for x in Q) for a in range(len(read)) for b in range(a)]
        out.append(dict(Q=len(Q),min=min(counts),sum=sum(counts)))
    return out
def validate(stage,arms,status=None):
    clock(stage+'_validation_before');rs=list(rows(G/(stage+'_rows.jsonl')));rb={(r['id'],r['trial']):r for r in rs};jobs=load(G/(stage+'_jobs.json'));ts=list(dict.fromkeys(q['trial'] for q in jobs))[:16];replayids=ts[:8]
    chars=coded=nulls=0;samples=[];original_replay=[];parent=None;sources={};split_checks=0
    for p in rows(G/(stage+'_packets.jsonl')):
        if p['trial'] in ts:samples.append(p)
        if p['trial'] in replayids:original_replay.append(p)
        if p['control']:
            assert parent['id']==p['parent_id'] and parent['trial']==p['trial'];A.BASE.T.S.null_verify(p,parent);nulls+=1;continue
        parent=p;chars+=verify(p)
        if p.get('code'):
            table=p['code']['table'];inv={tuple(v):a for a,v in enumerate(table)};prefix={tuple(v[:j]) for v in table for j in range(len(v))}
            for digits,frame in zip(p['pt'],p['frames']):
                letters=[];buf=[]
                for d in digits:
                    buf.append(d)
                    if tuple(buf) in inv:letters.append(inv[tuple(buf)]);buf=[]
                    else:assert tuple(buf) in prefix
                assert letters==frame['letters'] and buf==frame['terminal_prefix'];coded+=len(digits)
            h=hashlib.sha256(json.dumps(p['pt'],separators=(',',':')).encode()).hexdigest()
            if p['trial'] in sources:assert sources[p['trial']]==h
            else:sources[p['trial']]=h
        if p['trial'] in ts and p.get('early_split'):
            r=rb[p['id'],p['trial']];assert sum(p['early_split'][f] for f in ('equal_digit_hits','different_digit_hits'))==sum(r['lag_counts'][:4]);split_checks+=1
    clock(stage+'_physical_checkpoint')
    assert len(ts)==16 and collections.Counter(rb['K0',t]['language'] for t in ts)=={'en':8,'fi':8}
    slow=[]
    for p in samples:
        H=AUD.slow_detect(p['S']);assert H==p['H'],('slow detector',p['id'],p['trial'])
        r=rb[p['id'],p['trial']];hit,opp=AUD.slow_lags(p['S']);assert hit==r['lag_counts'] and opp==r['opportunities']
        fl=AUD.slow_floors(p['S'],H)
        for f in ('passages','extras','max_offsets','closures','closure_status','noncommuting','triangle_agreements','triangle_failures','hits','joint'):assert fl[f]==r[f],(p['id'],p['trial'],f)
        out=A.BASE.RED.independent(p['S'],H)
        for f in ('R','J','M','b','C6'):assert math.isclose(r[f],out[f],rel_tol=1e-10,abs_tol=1e-8),(f,r[f],out[f])
        assert sum(x==y for s in p['S'] for x,y in zip(s,s[1:]))==r['doubles']==0
        assert r['S2']==sum(hit[:32]);assert r['group_corner']==(fl['joint'] and 45<=r['S2']<=95 and sum(hit[:4])<=6 and sum(hit[4:8])>=8)
        if p.get('coverage'):
            cov=coverage_independent(p['key'])
            for a,b in zip(cov,p['coverage']):
                for f in a:assert a[f]==b[f],('coverage',f)
        slow.append(dict(trial=p['trial'],id=p['id'],language=p['language'],passages=len(H),R=r['R'],J=r['J'],M=r['M'],S2=r['S2'],coverage_checked=bool(p.get('coverage'))))
    clock(stage+'_slow_checkpoint')
    save('generated/'+stage+'_replay_jobs.json',[q for q in jobs if q['trial'] in replayids]);node('worker726.cjs',G/(stage+'_replay_jobs.json'),G/(stage+'_replay_packets.jsonl'),timeout=min(1200,clock(stage+'_seed_replay_before')))
    assert list(rows(G/(stage+'_replay_packets.jsonl')))==original_replay
    empty=G/(stage+'_empty_rebuild');empty.mkdir(exist_ok=False);z=A.aggregate(list(rows(G/(stage+'_rows.jsonl'))));v=A.finalize(list(rows(G/(stage+'_rows.jsonl'))),arms,status)
    prefix=stage.upper();save(prefix+'_SUMMARY.json',z,empty);(empty/(prefix+'_TABLE.md')).write_text(A.table(z));save(prefix+'_VERDICTS.json',v,empty);(empty/(prefix+'_VERDICTS.md')).write_text(A.verdict_md(v))
    rebuilt=[]
    for p in sorted(empty.iterdir()):assert p.read_bytes()==(D/p.name).read_bytes(),p.name;rebuilt.append(p.name)
    receipt=dict(status='PASS',stage=stage,independent_physical_characters=chars,independent_code_ticks=coded,all_nulls_checked=nulls,all_coded_sources_identical_within_block=True,slow_distinct_ids=ts,slow_packets=slow,early_split_recounts=split_checks,regenerated_ids=replayids,full_packet_identity=True,empty_rebuilt_tables=rebuilt)
    save(prefix+'_VALIDATION.json',receipt);clock(stage+'_validation_checkpoint');return receipt
if __name__=='__main__':
    stage=sys.argv[1];plan=load(D/'MAIN_STATUS.json') if stage=='main' else {};validate(stage,plan.get('arms',A.ARMS),plan.get('power_status'))
