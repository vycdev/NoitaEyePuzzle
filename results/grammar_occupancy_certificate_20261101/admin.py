print('OCCUPANCY_ADMIN_ENTRY',flush=True)
import os,sys,signal,faulthandler
faulthandler.enable(); signal.alarm(0)
from pathlib import Path
ROOT=Path(__file__).resolve().parent
os.environ.update(TMPDIR=str(ROOT/'generated/tmp'),XDG_CACHE_HOME=str(ROOT/'generated/cache'))
sys.path.insert(0,str(ROOT))
import json,time,hashlib,subprocess
from common import dump,js,specs
START='2026-11-01T16:25:23Z'
def now(): return time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())
def read(p): return json.loads(p.read_text())
def audit(name): return [json.loads(line) for line in (ROOT/'generated'/name/'AUDIT.jsonl').read_text().splitlines()]
def runtime():
    rs=[read(p) for p in sorted(ROOT.glob('*_RUNTIME.json'))]
    cpu=sum(r['child_cpu']+r['supervisor_cpu'] for r in rs)
    meter={}
    for r in rs:
        for k,v in r.get('meter',{}).items(): meter[k]=meter.get(k,0)+v
    return rs,cpu,meter
mode=sys.argv[1]
if mode=='checkpoint':
    with (ROOT/'CHECKPOINTS.jsonl').open('a') as f: f.write(js(dict(utc=now(),stage=sys.argv[2],detail=' '.join(sys.argv[3:])))+'\n')
elif mode=='freeze':
    commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    paths=['PROOF.md','PROTOCOL.md','common.py','primary.py','secondary.py','consumer.py','science.py','run.py','admin.py']
    pins={p:dict(sha256=hashlib.sha256((ROOT/p).read_bytes()).hexdigest(),blob=subprocess.check_output(['git','rev-parse',f'{commit}:results/grammar_occupancy_certificate_20261101/{p}'],text=True).strip()) for p in paths}
    dump(ROOT/'FREEZE.json',dict(original_commit=commit,original_utc=now(),start_utc=START,paper_commit='08e72f41',pins=pins,raw_commit=subprocess.check_output(['git','cat-file','-p',commit],text=True)))
elif mode=='pilot':
    law=read(ROOT/'generated/pilot_a/CONSUMER.json'); controls=read(ROOT/'generated/controls/CONTROLS.json')
    faults={name:read(ROOT/f'generated/{name}/CONSUMER.json') for name in ('pilot_shift','pilot_drop0')}
    aa=audit('pilot_a'); free=[r for r in aa if (r['id'].startswith('T/') and r['id'].split('/')[3]=='40') or (r['id'].startswith('N/') and r['id'].split('/')[3]=='U')]
    comp=[r for r in aa if r['id'] in ('T/3/CY/1/0/0/1','T/4/CY/1/0/0/1')]
    alt=[r for r in aa if r['id'].startswith('N/') and '/CY/ALT/' in r['id']]
    so=[r for r in aa if r['id'].startswith('N/') and '/SO/' in r['id']]
    effects=dict(free_count=len(free),free_avoid=sum(r['status']=='AVOID' for r in free),companion_count=len(comp),companion_forced1=sum(r['status']=='FORCED' and r['bound']==1 for r in comp),native_cy_alt_count=len(alt),native_cy_alt_forced=sum(r['status']=='FORCED' for r in alt),so_limited_count=sum(all(y<=int(r['id'].split('/')[1]) for y in r['reset_labels']) for r in so),so_count=len(so))
    rs,cpu,meter=runtime(); lawful_cpu=next(r['child_cpu']+r['supervisor_cpu'] for r in rs if r['name']=='pilot_a')
    forecast=200+cpu+len(rs)+2*(2*lawful_cpu+10)+60
    clean_faults=all(faults[name]['row_errors']=={'PHYSICAL_LAW':n} and not faults[name]['errors'] and faults[name]['parsed_rows']==8100 and faults[name]['audited_rows']==8100 and faults[name]['physical_mismatch_rows']==n for name,n in (('pilot_shift',8000),('pilot_drop0',7200)))
    effectpass=effects==dict(free_count=112,free_avoid=112,companion_count=2,companion_forced1=2,native_cy_alt_count=12,native_cy_alt_forced=12,so_limited_count=30,so_count=30)
    # Static full-run ceilings are frozen before pilot, not selected by outcomes.
    caps=dict(source_occurrences=81840,labels=5900000,graph_ops=100000000,transitions=2000000,parser_rows=42000,prefix_layers=350000,path_symbols=1100000,pair_ops=0)
    okay=law['accepted'] and law['audited_rows']==8160 and controls['pass_all'] and clean_faults and effectpass and forecast<600
    receipt=dict(utc=now(),passed=okay,lawful=law,faults=faults,effects=effects,measured_cpu=cpu,spent_cpu_with_prep=200+cpu+len(rs),factor2_inclusive_cpu_forecast=forecast,full_run_frozen_ceilings=caps,meter_so_far=meter)
    dump(ROOT/'PILOT.json',receipt); print(js(receipt))
    if not okay: raise RuntimeError('FAILED_REQUIRED_PILOT')
elif mode=='compare':
    if not read(ROOT/'PILOT.json')['passed']: raise RuntimeError('NO_MAIN_AUTHORITY')
    a=ROOT/'generated/main_a'; b=ROOT/'generated/main_b'
    files=('OBJECT.jsonl','SUMMARY.json','DECISION.json','REPORT.md','AUDIT.jsonl','CONSUMER.json')
    checks=[]
    for name in files:
        x=(a/name).read_bytes(); y=(b/name).read_bytes(); checks.append(dict(name=name,bytes=len(x),same=x==y,sha256=hashlib.sha256(x).hexdigest()))
    rs,cpu,meter=runtime(); inclusive=260+cpu+len(rs)
    okay=all(c['same'] for c in checks) and all(read(p/'CONSUMER.json')['accepted'] for p in (a,b))
    caps=dict(labels=6000000,graph_ops=100000000,transitions=2000000,parser_rows=42000,prefix_layers=350000,path_symbols=1100000)
    okay=okay and all(meter.get(k,0)<=v for k,v in caps.items()) and meter['query_rows']+meter['report_rows']<=100000 and inclusive<=600
    aa=audit('main_a'); from collections import Counter
    groups={}
    for r in aa:
        parts=r['id'].split('/'); key='/'.join(parts[:3]) if parts[0]=='T' else '/'.join(parts[:4])
        g=groups.setdefault(key,dict(rows=0,statuses=Counter(),bounds=Counter(),max_witness=0,reset_label_counts=set()))
        g['rows']+=1; g['statuses'][r['status']]+=1
        if r['bound'] is not None: g['bounds'][r['bound']]+=1
        g['max_witness']=max(g['max_witness'],r['lasso_symbols']); g['reset_label_counts'].add(len(r['reset_labels']))
    for g in groups.values(): g['statuses']=dict(g['statuses']); g['bounds']=dict(g['bounds']); g['reset_label_counts']=sorted(g['reset_label_counts'])
    dump(ROOT/'MAIN_COMPARE.json',dict(utc=now(),passed=okay,streams=checks,bytes=sum(c['bytes'] for c in checks),groups=groups))
    dump(ROOT/'RUNTIME_SUMMARY.json',dict(utc=now(),measured_supervised_cpu=cpu,conservative_inclusive_cpu=inclusive,preparation_delivery_charge=260,launch_tail_charge=len(rs),handles=len(rs),collected=sum(r['collected'] for r in rs),failures=sum(r['exit'] not in (0,130) for r in rs),stalls=sum(r['classification']=='STARTUP_STALL' for r in rs),meter=meter))
    print(js(dict(passed=okay,conservative_inclusive_cpu=inclusive,meter=meter,bytes=sum(c['bytes'] for c in checks))))
    if not okay: raise RuntimeError('FAILED_REBUILD_OR_CAP')
elif mode=='manifest':
    files={}
    for p in sorted((ROOT/'generated').rglob('*')):
        if p.is_file(): files[str(p.relative_to(ROOT))]=dict(bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
    dump(ROOT/'GENERATED_MANIFEST.json',dict(utc=now(),files=files,total_bytes=sum(r['bytes'] for r in files.values())))
else: raise ValueError(mode)
