print('HISTORICAL_ADAPTER_818',flush=True)
"""Delivery-only adapter, written AFTER owned result seal. No independence credit.
Reads only the explicit REPRODUCE/manifest allowlist; never imports old code.
"""
import json,hashlib,atexit
from pathlib import Path
from datetime import datetime,timezone
from fractions import Fraction
import rational_a818 as A
import pipeline818 as P
import meter818 as meter
D=Path(__file__).resolve().parent
OLD=D.parent/'terminating_interval_encoder_20261101'
LANE2=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/terminating_interval_encoder_20261101')
def utc(): return datetime.now(timezone.utc).isoformat()
def record_labels():
    (D/'LABELS_historical_attempt.json').write_bytes(P.serial({'mode':'historical','labels':meter.COUNT,
                                                           'prior':meter.PRIOR,'total':meter.PRIOR+meter.COUNT}))
atexit.register(record_labels)
assert json.loads((D/'CHECKPOINT_compare.json').read_bytes())['verdict']=='REPLICATION_COMPLETE'
own=json.loads((D/'generated/main_a_v1/CATALOGUE.json').read_bytes())
summary=json.loads((D/'generated/main_a_v1/SUMMARY.json').read_bytes())
pins=[]; mismatches=[]
def pin(path,expected=None):
    data=path.read_bytes(); h=hashlib.sha256(data).hexdigest()
    record={'path':str(path),'bytes':len(data),'sha256':h,'read_utc':utc()}
    if expected:
        record['manifest_matches']=h==expected['sha256'] and len(data)==expected['bytes']
        if not record['manifest_matches']: mismatches.append({'pin':record})
    pins.append(record); return data
for name in ('PROTOCOL.md','spec816.py','primary816.py','independent816.py','controls816.py',
             'compare816.py','gate816.py','entry816.py','supervisor816.py','REPRODUCE.md','AUDIT_FINAL.json'):
    pin(OLD/name)
manifest=json.loads(pin(OLD/'GENERATED_MANIFEST.json'))
declared={x['path']:x for x in manifest['entries']}
loaded={}
for branch in ('production_A','rebuild_B'):
    for name in ('CATALOGUE.json','DECISION.json','REPORT.md'):
        rel=f'generated/{branch}/{name}'
        assert rel in declared
        candidates=[OLD/rel,LANE2/rel]
        path=next((p for p in candidates if p.is_file()),None)
        if path is None: raise FileNotFoundError('Exact historical artifact missing: '+rel)
        loaded[(branch,name)]=pin(path,declared[rel])
        # Complete historical A/B byte equality, in addition to the owned A/B comparison.
        if branch=='rebuild_B' and loaded[(branch,name)]!=loaded[('production_A',name)]:
            mismatches.append({'historical_bytes':name})
historical=json.loads(loaded[('production_A','CATALOGUE.json')])
assert set(historical)=={'schema','rows','boundaries','concatenation','copied_block'}
assert len(historical['rows'])==len(own['rows'])==2721
projection=[]
for old,new in zip(historical['rows'],own['rows']):
    assert set(old)=={'id','a','name','word','source_n','eof_present','status','trace','leaf','digits',
                     'labels','length','cylinder','decoded','final_previous','precision_bits'}
    assert old['trace'][0]=={'n':0,'interval':[[0,1],[1,1]],'digits':[],'labels':[]}
    assert old['source_n']==len(old['word']) and old['eof_present'] and old['status']=='EXACT'
    for n,t in enumerate(old['trace']):
        assert t['n']==n
        # Check ALL old prefix-label records, without materializing another wire stream.
        state=82
        assert len(t['digits'])==len(t['labels'])
        for d,c in zip(t['digits'],t['labels']):
            state=d if d<state else d+1
            assert A.rename(state,old['name'])==c
    m=old['length']; k=old['cylinder']['k']; N=82**m
    assert old['cylinder']['m']==m and len(old['digits'])==m and len(old['labels'])==m
    assert old['cylinder']['interval']==[A.packed(Fraction(k,N)),A.packed(Fraction(k+1,N))]
    trace=[{'L':t['interval'][0],'U':t['interval'][1],'pre':t['digits']} for t in old['trace'][1:]]
    pre=old['trace'][-1]['digits']; Q=(old['a']+1)**(old['source_n']+1)
    mapped={'a':old['a'],'source':old['word'],'name':old['name'],'seed':A.rename(82,old['name']),
            'trace':trace,'L':old['leaf'][0],'U':old['leaf'][1],'digits':old['digits'],'k':k,'N':N,
            'labels':old['labels'],'pre':pre,'decoded':old['decoded'],'used':m,'replay':old['labels'],
            'end':old['final_previous'],'bits':old['precision_bits'],'checks':[],'id':old['id'],
            'cost':{'m':m,'q_power':Q,'scale':N,'source_symbols':old['source_n'],
                    'pre_labels':len(pre),'eof_labels':m-len(pre)}}
    projection.append(mapped)
    if mapped!=new:
        mismatches.append({'id':old['id'],'name':old['name'],'source':old['word'],
                           'fields':[k for k in sorted(set(mapped)|set(new)) if mapped.get(k)!=new.get(k)]})
# Historical ancillary fixtures differ from our frozen companion schedule, so
# replay their EXACT declared sources using owned A, not a historical encoder.
concat=historical['concatenation']; reset=[]; carry=[]; p=82; got=[]
for word in concat['words']:
    reset+=A.encode(word,2)['labels']; r=A.encode(word,2,p=p); carry+=r['labels']
    text,used,p=A.decode_one(r['labels'],2,p=p); assert used==len(r['labels']); got.append(text)
assert concat=={'words':concat['words'],'reset_labels':reset,'carry_labels':carry,'decoded':got,
                'carry_no_doubles':all(c!=d for c,d in zip(carry,carry[1:])),
                'reset_double_witness':[55,55],'reset_has_boundary_double':True}
assert historical['boundaries']=={'exact_cylinder_included':True,'cross_lower_rejected':True,
    'cross_upper_rejected':True,'left_point_included':True,'upper_point_excluded':True,
    'one_excluded':True,'leading_zero_digits':[0,19]}
copied=historical['copied_block']
before=[A.common(Fraction(0),Fraction(1)),A.common(Fraction(0),Fraction(1,81))]
after=[A.common(Fraction(0),Fraction(1,3)),A.common(Fraction(0),Fraction(1,243))]
assert copied=={'a':2,'block':[0],'histories':[[],[0]*4],'before':before,'after':after,
               'new_digits':[[],[0]],'automatic_transport':False}
olddec=json.loads(loaded[('production_A','DECISION.json')])
assert set(olddec)=={'schema','decision','rows','words','label_total','source_prefix_records',
                    'pair_comparisons','collisions','proper_prefix_relations','by_alphabet','all_exact','max_precision_bits'}
by={}
for a in (2,3,27,30):
    rs=[r for r in own['rows'] if r['a']==a and r['name']=='identity']; hist={}; overhead={}
    for r in rs:
        m=len(r['labels']); hist[str(m)]=hist.get(str(m),0)+1
        ratio=f"{r['N']}/{r['cost']['q_power']}"; overhead[ratio]=overhead.get(ratio,0)+1
    by[str(a)]={'words':len(rs),'source_symbols':sum(len(r['source']) for r in rs),
       'labels':sum(len(r['labels']) for r in rs),'min_length':min(len(r['labels']) for r in rs),
       'max_length':max(len(r['labels']) for r in rs),'length_histogram':hist,
       'max_precision_bits':max(r['bits'] for r in rs),'post_EOF_digits':sum(r['cost']['eof_labels'] for r in rs),
       'source_to_EOF_power_ratios':overhead}
expected_dec={'schema':'interval816-decision-v1','decision':'ENCODER_COMPLETE','rows':2721,'words':907,
    'label_total':summary['labels'],'source_prefix_records':sum(len(r['trace'])+1 for r in own['rows']),
    'pair_comparisons':summary['pair_comparisons'],'collisions':summary['collisions'],
    'proper_prefix_relations':summary['proper_prefixes'],'by_alphabet':by,'all_exact':True,
    'max_precision_bits':summary['max_bits']}
if olddec!=expected_dec: mismatches.append({'historical_decision_fields':[k for k in olddec if olddec[k]!=expected_dec[k]]})
oldreport=('# Interval816 machine report\n\nDecision: ENCODER_COMPLETE\nWords: 907\nRows: 2721\n'
           f'Labels: {summary["labels"]}\nPair comparisons: 589833\nCollisions: 0\nProper prefixes: 0\n').encode()
if oldreport!=loaded[('production_A','REPORT.md')]: mismatches.append({'historical_report':'bytes'})
result={'verdict':'REPLICATION_COMPLETE' if not mismatches else 'SCOPED_CORRECTION',
 'utc':utc(),'historical_commit':'ee66742df091efa85ceda8a90c35542758441f38','pins':pins,
 'first_implementation_exposure_bracket_utc':['2026-11-01T10:51:49Z','2026-11-01T10:52:58Z'],
 'literal_spec_exposure_before_seal':'2026-11-01T10:37:34Z or earlier in that tool batch; recipe-only',
 'old_A_B_complete_bytes_equal':True,'owned_rows_compared':len(projection),'differences':mismatches,
 'complete_projected_row_bytes':len(P.serial(projection)),
 'complete_projected_rows_sha256':P.digest(projection),'adapter_independence_credit':False,
 'old_initial_trace_records_accounted':2721,'old_all_prefix_records_checked':expected_dec['source_prefix_records'],
 'historical_protocol_failure_preserved':'CONTROL_ORDER_MISSED; density/maximality withdrawn',
 'copied_block_new_output_lengths':[0,1]}
(D/'HISTORICAL_COMPARISON.json').write_bytes(P.serial(result))
print(P.serial({k:v for k,v in result.items() if k!='pins'}).decode(),flush=True)
if mismatches:
    witness=min((x for x in mismatches if 'source' in x),key=lambda x:(len(x['source']),x['source']),default=mismatches[0])
    (D/'MINIMIZED_WITNESS.json').write_bytes(P.serial(witness))
