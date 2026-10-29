"""Frozen sequential census and independent audit; no Eye inputs."""
import collections,datetime,hashlib,json,shutil,sys,time
from fractions import Fraction
from pathlib import Path
from precheck_257 import G,lines
import pipeline_257 as P
import physical_257 as A
from power_257 import alternate
from exact_tests_257 import holm
O=Path(__file__).resolve().parent; B=O/'generated'; B.mkdir(exist_ok=True)
CODE=['precheck_257.py','physical_257.py','pipeline_257.py','exact_tests_257.py','preparation_257.py','power_257.py','census_257.py']
def stamp(stage):
    now=datetime.datetime.now(datetime.timezone.utc);start=datetime.datetime.fromisoformat('2026-10-29T19:02:25+00:00');delta=(now-start).total_seconds()
    with (O/'CLOCK_257.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':now.isoformat(),'elapsed':delta})+'\n')
    assert delta<10800-1200, 'delivery reserve reached'
    print(stage,round(delta,1),flush=True)
def pin(p):
    data=Path(p).read_bytes();return {'path':str(Path(p).resolve()),'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def verify_seal():
    seal=json.loads((O/'FROZEN_257.json').read_text())
    for r in seal['files']:assert pin(r['path'])==r

def inputs():
    jobs=[j for j in json.loads((G/'main_v2_jobs.json').read_text()) if j['id']=='TB3']; p=[x for x in lines(G/'main_v2_packets.jsonl') if x['id']=='TB3']; s=[x for x in lines(G/'main_v2_scores.jsonl') if x['id']=='TB3']
    assert len(jobs)==len(p)==len(s)==256
    pk={x['trial']:x for x in p};sc={x['trial']:x for x in s};assert len(pk)==len(sc)==256 and set(pk)==set(sc)=={x['trial'] for x in jobs}
    for j in jobs:
        for k in ('id','trial','source_trial','key_trial','stage'):assert j[k]==pk[j['trial']][k]
    for k in ('source_trial','key_trial','source_hash','baseline_source_hash','key_hash'):assert len({q[k] for q in p})==256
    return jobs,pk,sc

def freeze():
    stamp('freeze after pilot');prep=json.loads((O/'PREPARATION_257.json').read_text());power=json.loads((O/'POWER_257.json').read_text());assert prep['status']==power['status']=='PASS'
    inputs_to_pin=[O/x for x in CODE]+[G/x for x in ('main_v2_jobs.json','main_v2_packets.jsonl','main_v2_scores.jsonl')]+[O/'PREPARATION_257.json',O/'POWER_257.json',O/'JOIN_AND_PRECHECK.json',Path('results/canonical_saved_card_census_20261029/DEFINITIONS.md')]
    spec={'tests':'six floor hits and b/C6/S2; two-sided exact stratified hypergeometric / doubled midrank subset sums; inclusive absolute centered tails; Holm-9 alpha .01','primary_onset':'b>=110.904 and S2<=66 and C6>=32.5091324 and S2>0 and early*1000<=227*S2','structure':'172 six packet floors and triangle-veto; UNKNOWN closure no hit','selector':'all 256 TB3 main V2 jobs; mechanical audit fixed 8 plus every primary onset; no replacement','files':[pin(x) for x in inputs_to_pin]}
    (O/'FROZEN_257.json').write_text(json.dumps(spec,indent=2)+'\n');verify_seal();stamp('freeze checkpoint')

def census():
    stamp('census begins');verify_seal();jobs,pk,sc=inputs();out=[P.make_row(pk[j['trial']],sc[j['trial']]) for j in jobs];assert collections.Counter(r['language'] for r in out)=={'en':128,'fi':128}
    P.export(out,B/'census.jsonl');assert P.check_file(B/'census.jsonl',out)
    # Close and hash data before computing or inspecting the statistical tables.
    seal={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':[pin(B/'census.jsonl')],'count':len(out)}
    (O/'CLOSED_CENSUS_257.json').write_text(json.dumps(seal,indent=2)+'\n');stamp('census sealed')
    assert P.finalize(B/'census.jsonl',out,B/'aggregate.json')=='PASS';stamp('aggregate checkpoint')

def audit():
    stamp('independent audit begins');verify_seal();sealed=json.loads((O/'CLOSED_CENSUS_257.json').read_text());assert all(pin(x['path'])==x for x in sealed['files'])
    jobs,pk,sc=inputs();rows=P.jsonrows(B/'census.jsonl');expected=[P.make_row(pk[j['trial']],sc[j['trial']]) for j in jobs];assert P.validate(rows,expected)
    fixed={x['trial'] for x in json.loads((O/'JOIN_AND_PRECHECK.json').read_text())['fixed_eight_exact_recounts']};targets=fixed|{r['trial'] for r in rows if r['onset']};physical=[]
    for trial in sorted(targets):
        q=pk[trial];H=A.detect(q['S']);assert H==q['H'];structure=A.audit_structure(q['S'],H)
        for k,v in structure.items():assert sc[trial][k]==v,(trial,k,v,sc[trial][k])
        assert A.codec(q)==1027;physical.append(trial)
    aggregate=json.loads((B/'aggregate.json').read_text())['result'];independent=[]
    for key in P.FIELDS+P.SCALARS:
        strata=[]
        for lang in ('en','fi'):
            subset=[r for r in rows if r['language']==lang];vals=[r['hits'][key] if key in P.FIELDS else Fraction(r[key]) for r in subset]
            strata.append((vals,[r['onset'] for r in subset]))
        p=alternate(strata,key in P.FIELDS);old=aggregate['tests'][key];assert p==Fraction(old['numerator'],old['denominator']);independent.append(p)
    adj,dec=holm(independent)
    for key,p,d in zip(P.FIELDS+P.SCALARS,adj,dec):
        r=aggregate['tests'][key];assert p==Fraction(r['holm_adjusted']['numerator'],r['holm_adjusted']['denominator']) and d==r['reject_at_0.01']
    # Rebuild each aggregate cell with independent trial sets and set intersections.
    for lang in ('en','fi','pooled'):
        part={r['trial'] for r in rows if lang=='pooled' or r['language']==lang};on={r['trial'] for r in rows if r['onset']};off=part-on
        for k in P.FIELDS:
            hits={r['trial'] for r in rows if r['hits'][k]};onpart=part&on;t=aggregate['tables'][lang][k]
            assert t['onset_hit_miss']==[len(onpart&hits),len(onpart-hits)] and t['nononset_hit_miss']==[len(off&hits),len(off-hits)]
        hits={r['trial'] for r in rows if all(r['hits'].values())}
        assert aggregate['all_hit_intersection'][lang]=={'true':len(part&on&hits),'false':len(off&hits)}
    clean=B/'clean';clean.mkdir(exist_ok=True);P.export(expected,clean/'census.jsonl');assert (clean/'census.jsonl').read_bytes()==(B/'census.jsonl').read_bytes()
    assert P.finalize(clean/'census.jsonl',expected,clean/'aggregate.json')=='PASS';assert (clean/'aggregate.json').read_bytes()==(B/'aggregate.json').read_bytes()
    result={'status':'PASS','physical_trials':physical,'physical_packets':len(physical),'full_recounts':len(rows),'independent_p_values':list(map(str,independent)),'tables_and_intersections':'PASS','clean_bytes':'PASS','discrepancies':[]}
    (O/'VALIDATION_257.json').write_text(json.dumps(result,indent=2)+'\n');stamp('independent audit checkpoint')
    manifest={'files':[pin(p) for p in [B/'census.jsonl',B/'aggregate.json',B/'clean/census.jsonl',B/'clean/aggregate.json']],'regenerate':'python census_257.py census; python census_257.py audit, from task directory with repository on cwd and fixed original inputs; overwrites task-local generated files'}
    (O/'GENERATED_MANIFEST_257.json').write_text(json.dumps(manifest,indent=2)+'\n')
if __name__=='__main__':{'freeze':freeze,'census':census,'audit':audit}[sys.argv[1]]()
