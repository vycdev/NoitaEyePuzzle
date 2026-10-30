"""Conservative NULL_REACHES correction; all first-cohort evidence retained."""
import datetime as dt,json,sys
import study as S
original_aggregate=S.aggregate
def aggregate(rows,n):
    z=original_aggregate(rows,n);base=z['K0']['joint_rate']
    for a in S.ARMS:
        if a not in z:continue
        o=z[a];q=z[a+'_NULL']
        partial=q['joint_rate']>=base and ((q['S2'] is not None and 45<=q['S2']<=95) or (q['E8'] is not None and q['E8']<=.30))
        o['null_partial_criteria']=partial
        o['verdict']='DOUBLES_KILL' if o['doubles'] else 'NULL_REACHES' if partial and o['joint_count']>=1 else 'NONE' if not o['partial_criteria'] else 'CANDIDATE' if o['full_criteria'] else 'PARTIAL'
    return z
S.aggregate=aggregate
def prepare():
    S.clock('amended_rehearsal_before');S.checkseal('MAIN_FREEZE.json')
    root=S.G/'amended_controls';root.mkdir(exist_ok=False)
    tests=[]
    expected=['DOUBLES_KILL','NULL_REACHES','NONE','PARTIAL','CANDIDATE','PARTIAL','NONE','NONE','CANDIDATE']
    for i,want in enumerate(expected):
        rows=json.loads((S.G/f'controls/branch{i}.json').read_text());z=aggregate(rows,32);assert z['SUM83']['verdict']==want
        S.dump(root/f'branch{i}.json',rows);S.export(root/f'branch{i}_result',z);tests.append(dict(fixture=i,want=want,got=z['SUM83']['verdict']))
    # These new fixtures would have leaked partial/full verdicts under v1.
    for j,mode in enumerate(('S2_ONLY','E8_ONLY','CANDIDATE_WITH_PARTIAL_NULL'),9):
        rows=json.loads((S.G/'controls/branch3.json').read_text())
        for r in rows:
            if r['id']=='SUM83_NULL':
                r['hits']={k:True for k in S.C.FLOORS};r.update(S.C.FLOORS);r['joint']=True;r['closure_status']='AT_LEAST'
            if r['id'].startswith('SUM83'):
                s,e=(70,28) if mode=='S2_ONLY' else (100,20) if mode=='E8_ONLY' else ((70,14) if r['id']=='SUM83' else (70,28))
                r['lag_counts']=[0]*64;r['lag_counts'][0]=e;r['lag_counts'][8]=s-e;r['S2']=s;r['E8']=e/s;r['counts']=[e,0,s-e,0,0]
        S.dump(root/f'branch{j}.json',rows);rows=json.loads((root/f'branch{j}.json').read_text());z=aggregate(rows,32)
        assert z['SUM83']['verdict']=='NULL_REACHES';S.export(root/f'branch{j}_result',z)
        tests.append(dict(fixture=j,case=mode,want='NULL_REACHES',got=z['SUM83']['verdict']))
    # The measurement/power gate is unchanged; replay its exact excluded rows.
    p=S.readrows(S.G/'pilot/scores.jsonl');gate=json.loads((S.D/'PILOT_GATE.json').read_text())
    assert S.family(p,'K0_NULL')==gate['separation'] and S.family(p,'K0_KILL')==gate['planted_kill'] and gate['status']=='PASS'
    S.dump(S.D/'AMENDMENT.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),reason='The initial frozen full-null conjunction was too narrow: an own null reproducing a PARTIAL result must also kill that result. NULL_REACHES now uses the same partial OR predicate as the original arm, with original joint_count>=1; full is a subset.',old_cohort='initial main475100000 retained intact and excluded from confirmatory final cohort',exposure='All initial main summaries had been viewed before this conservative correction. No formula, parameter, source, counter, seed namespace or floor changed.',old_rule_pins=[S.pin(S.D/x) for x in ('MAIN_FREEZE.json','MAIN.json','MAIN.md','MAIN_SEAL.json')],fresh_cohort_base=475200000,pre_freeze_rehearsal=tests,pilot_replayed='identical Holm tests on same eight excluded groups; PASS',final_verdict='DOUBLES_KILL if doubles>0; else NULL_REACHES if null partial predicate and original joint_count>=1; else NONE if original partial predicate false; else CANDIDATE if original full predicate; else PARTIAL'))
    S.clock('amended_controls_checkpoint');S.seal('AMENDED_MAIN_FREEZE.json')
def main():
    S.checkseal('AMENDED_MAIN_FREEZE.json');S.stage('main_v2',475200000,32);S.checkseal('AMENDED_MAIN_FREEZE.json');S.clock('stage4_amended_main_checkpoint')
def replay():
    S.clock('amended_audit_before');S.checkseal('AMENDED_MAIN_FREEZE.json');g=S.G/'main_v2';dst=g/'replayed_packets.jsonl'
    S.node('worker.cjs',g/'jobs.json',dst,S.START.timestamp()+S.CAP-180)
    assert dst.read_bytes()==(g/'packets.jsonl').read_bytes()
    qs=S.readrows(dst);old=S.readrows(g/'scores.jsonl');new=[S.score(q) for q in qs];assert new==old
    by={(q['trial'],q['id']):q for q in qs};chars=0
    for q in qs:
        if not q['control']:chars+=S.verify(q)
        else:S.null_verify(q,by[q['trial'],q['parent_id']])
    z=aggregate(new,32);assert z==json.loads((S.D/'MAIN_V2.json').read_text());S.export(g/'replay_summary',z)
    assert (g/'replay_summary.md').read_text()==(S.D/'MAIN_V2.md').read_text()
    S.dump(S.D/'AMENDED_REPLAY.json',dict(stage='main_v2',packet_bytes='exact match',score_rows='all384 exact',aggregate='exact',prose='exact',physical_forward_inverse_characters=chars,rows=len(new),pin=S.pin(dst)))
    S.clock('amended_audit_checkpoint')
if __name__=='__main__':{'prepare':prepare,'main':main,'replay':replay}[sys.argv[1]]()
