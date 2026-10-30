from common705 import *
import analysis705 as A
sys.path.insert(0,str(D/'reused611'))
from second599 import verify
import audit611 as AUD
clock('validation_before')
stage='main' if load(D/'MAIN_STATUS.json')['n'] else 'pilot';rs=list(rows(G/(stage+'_rows.jsonl')));rb={(r['id'],r['trial']):r for r in rs}
jobs=load(G/(stage+'_jobs.json'));ts=list(dict.fromkeys(q['trial'] for q in jobs))[:16];replayids=ts[:8];samples=[];original_replay=[];parent=None
chars=0;codechars=0;nulls=0;terminal=collections.Counter();realized=[]
for p in rows(G/(stage+'_packets.jsonl')):
    if p['trial'] in ts:samples.append(p)
    if p['trial'] in replayids:original_replay.append(p)
    if p['control']:
        assert parent['id']==p['parent_id'] and parent['trial']==p['trial'];A.T.S.null_verify(p,parent);nulls+=1;continue
    parent=p
    chars+=verify(p)
    if 'code' not in p:continue
    table=p['code']['table'];inv={tuple(v):a for a,v in enumerate(table)};prefixes={tuple(v[:j]) for v in table for j in range(len(v))}
    for digits,frame in zip(p['pt'],p['frames']):
        letters=[];buf=[]
        for d in digits:
            buf.append(d)
            if tuple(buf) in inv:letters.append(inv[tuple(buf)]);buf=[]
            else:assert tuple(buf) in prefixes
        assert letters==frame['letters'] and buf==frame['terminal_prefix'];assert [d for a in letters for d in table[a]]+buf==digits;codechars+=len(digits);terminal[len(buf)]+=1
    # Exact realized equal-letter donor durations are report-only; no selection.
    events=p['source_receipt']['events'];groups=collections.defaultdict(list)
    for e in events:groups[e['donor'],e['letter_duration']].append(e)
    ok=total=0
    for es in groups.values():
        for e,f in itertools.combinations(es,2):
            a=p['frames'][e['body']]['letters'][e['letter_at']:e['letter_at']+e['letter_duration']];b=p['frames'][f['body']]['letters'][f['letter_at']:f['letter_at']+f['letter_duration']];total+=1;ok+=len(a)==len(b)==e['letter_duration'] and a==b
    realized.append(dict(trial=p['trial'],id=p['id'],exact_copy_pairs=ok,requested_copy_pairs=total))
clock('validation_physical_checkpoint')
assert collections.Counter(rb['K0',t]['language'] for t in ts)=={'en':8,'fi':8}
slow=[]
for p in samples:
    H=AUD.slow_detect(p['S']);assert H==p['H'],('slow detector',p['id'],p['trial'])
    r=rb[p['id'],p['trial']];hit,opp=AUD.slow_lags(p['S']);assert hit==r['lag_counts'] and opp==r['opportunities']
    out=A.RED.independent(p['S'],H,A.T.S.C)
    for f in ('R','J','M','b','C6'):
        assert math.isclose(r[f],out[f],rel_tol=1e-10,abs_tol=1e-8),(f,r[f],out[f])
    assert sum(x==y for s in p['S'] for x,y in zip(s,s[1:]))==r['doubles']==0
    slow.append(dict(trial=p['trial'],id=p['id'],language=p['language'],passages=len(H),R=r['R'],J=r['J'],M=r['M']))
clock('validation_slow_checkpoint')
save('generated/replay_jobs.json',[q for q in jobs if q['trial'] in replayids]);node('coded705.cjs',G/'replay_jobs.json',G/'replay_packets.jsonl',timeout=clock('validation_regenerate'));replayed=list(rows(G/'replay_packets.jsonl'));assert replayed==original_replay
# Rebuild canonical JSON/Markdown from serialized rows in a genuinely empty dir.
empty=G/'empty_rebuild';empty.mkdir(exist_ok=False)
arms=load(D/'SELECTION.json')['kept'] if stage=='main' else load(D/'MENU.json')['arms'];status='UNPOWERED_COHORT' if load(D/'POWER.json')['status']=='UNPOWERED_COHORT' else None
z=A.aggregate(list(rows(G/(stage+'_rows.jsonl'))));v=A.finalize(list(rows(G/(stage+'_rows.jsonl'))),arms,status)
prefix=stage.upper();save(prefix+'_SUMMARY.json',z,empty);(empty/(prefix+'_TABLE.md')).write_text(A.table(z));save(prefix+'_VERDICTS.json',v,empty);(empty/(prefix+'_VERDICTS.md')).write_text(A.verdict_md(v))
rebuilt=[]
for p in empty.iterdir():
    if stage=='pilot' and 'VERDICTS' in p.name:continue
    assert p.read_bytes()==(D/p.name).read_bytes(),p.name;rebuilt.append(p.name)
for x in load(D/'PRE_PILOT_SEAL.json')['files']:
    if x['path'].endswith(('analysis705.py','coded705.cjs','base705.cjs','controls705.cjs','PROTOCOL.json','MENU.json','THEORY.md')):assert pin(ROOT/x['path'])==x,x['path']
save('REALIZED_SOURCE_COPIES.json',dict(stage=stage,exact_pairs=sum(x['exact_copy_pairs'] for x in realized),requested_pairs=sum(x['requested_copy_pairs'] for x in realized),by_arm={a:dict(exact=sum(x['exact_copy_pairs'] for x in realized if x['id']==a),requested=sum(x['requested_copy_pairs'] for x in realized if x['id']==a)) for a in arms},scope='Letter-coordinate donors after tick genealogy conditioning; not all desired632 motif copies necessarily survive. This measures that explicit source cost, without resampling or changing verdict.'))
save('VALIDATION.json',dict(status='PASS',stage=stage,independent_reencrypted_decoded_characters=chars,independent_code_roundtrip_ticks=codechars,terminal_prefix_lengths=dict(terminal),null_packets_checked=nulls,slow_distinct_blocks=ts,slow_balance=dict(en=8,fi=8),slow_packets=slow,regenerated_distinct_blocks=replayids,regenerated_packets=len(replayed),regeneration_full_object_identity=True,empty_tables_rebuilt=rebuilt,canonical_bytes_identical=True,frozen_scientific_code_unchanged=True))
clock('validation_checkpoint')
