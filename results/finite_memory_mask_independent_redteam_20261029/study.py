"""Owned serial runner for step292. Standard library + clang++; no old engine imports."""
import argparse
import copy
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import random
import shutil
import struct
import subprocess
import sys
import time

for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[name] = '1'
os.environ['PYTHONDONTWRITEBYTECODE'] = '1'
ROOT = Path(__file__).resolve().parent
GEN = ROOT/'generated'
START = datetime.fromisoformat('2026-10-29T20:25:00+00:00')
CAP = 10800
RESERVE = 1200
SEED = 292000000
from clauses import solve
from registers import encode, decode, witness, check_witness
from audit import digest, manifest, validate, finalize, compare, canonical_table, canonical_report

def save(path, obj):
    Path(path).write_text(json.dumps(obj,indent=2,sort_keys=True)+'\n')

def clock(stage, research=True):
    utc = datetime.now(timezone.utc); elapsed = (utc-START).total_seconds()
    anchor = ROOT/'ANCHOR.json'
    if not anchor.exists():
        save(anchor,{'monotonic':time.monotonic(),'already_charged':elapsed})
    a = json.loads(anchor.read_text())
    charge = max(elapsed,a['already_charged']+time.monotonic()-a['monotonic'])
    rec = {'stage':stage,'utc':utc.isoformat(),'charged_seconds':round(charge,6),'remaining_seconds':round(CAP-charge,6)}
    with (ROOT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(rec)+'\n')
    assert charge < CAP-(RESERVE if research else 0), rec
    return rec

def spec(id,n,p,k,tm,target):
    assert 0<=p<=n<=55 and n-p<=25 and 1<=k<=8 and tm in ('OLD','UPDATED') and 0<=target<2**n
    return {'id':id,'n':n,'prefix':p,'k':k,'timing':tm,'target':target}

def family(target, tag):
    return [spec(f'{tag}_{tm}_k{k}',49,24,k,tm,target) for tm in ('UPDATED','OLD') for k in range(1,9)]

def physical_target(edits,n,k,tm):
    pre = [0]*k; left = [0]*n; right = [int(j+1 in edits) for j in range(n)]
    l = encode(left,pre,2,tm)['outputs']; r = encode(right,pre,2,tm)['outputs']
    return sum((a!=b)<<j for j,(a,b) in enumerate(zip(l,r)))

def compile_all():
    GEN.mkdir(exist_ok=True)
    for source in ('interval_enum','physical_oracle'):
        r = subprocess.run(['clang++','-std=c++17','-O3','-DNDEBUG',str(ROOT/(source+'.cpp')),'-o',str(GEN/source)],capture_output=True,text=True)
        assert r.returncode == 0, r.stderr

def enum(specs, directory):
    d = Path(directory); d.mkdir(parents=True,exist_ok=True)
    commands = []; paths = {}
    for s in specs:
        path = d/(s['id']+'.masks.u32'); paths[s['id']] = str(path)
        commands.append(' '.join(map(str,[s['id'],s['n'],s['prefix'],s['k'],int(s['timing']=='OLD'),s['target'],path])))
    before = time.monotonic()
    r = subprocess.run([str(GEN/'interval_enum')],input='\n'.join(commands)+'\n',capture_output=True,text=True)
    assert r.returncode == 0, r.stderr
    rows = [json.loads(line) for line in r.stdout.splitlines()]
    assert [x['id'] for x in rows] == [x['id'] for x in specs]
    save(d/'ENUMERATION.json',rows)
    return rows,paths,time.monotonic()-before

def build(specs, directory, rawdir):
    d = Path(directory); d.mkdir(parents=True,exist_ok=True)
    rows,paths,seconds = enum(specs,rawdir)
    cells = []; certs = {}; ws = {}
    for s,a in zip(specs,rows):
        b = solve(s['n'],s['prefix'],s['k'],s['timing'],s['target'])
        assert all(a[x] == b[x] for x in ('poly','incidence','degree_incidence'))
        m = s['n']-s['prefix']; total = sum(b['poly']); nonzero = [e for e,v in enumerate(b['poly']) if v]
        assert a['count'] == total
        c = dict(s,status='FEASIBLE' if total else 'IMPOSSIBLE',count=total,
                 poly=b['poly'],incidence=b['incidence'],degree_incidence=b['degree_incidence'],
                 min_edits=min(nonzero) if nonzero else None,max_edits=max(nonzero) if nonzero else None,
                 forced_edits=[s['prefix']+j+1 for j,v in enumerate(b['incidence']) if v==total] if total else None,
                 optional_edits=[s['prefix']+j+1 for j,v in enumerate(b['incidence']) if 0<v<total] if total else None,
                 forced_agreements=list(range(1,s['prefix']+1))+[s['prefix']+j+1 for j,v in enumerate(b['incidence']) if not v] if total else None,
                 right_strings={str(A):sum(v*(A-1)**e for e,v in enumerate(b['poly'])) for A in (2,3,4)},
                 uniform_right={str(A):{'numerator':sum(v*(A-1)**e for e,v in enumerate(b['poly'])),'denominator':A**m} for A in (2,3,4)},
                 uniform_masks={'numerator':total,'denominator':2**m},
                 accounting={'candidates':2**m,'tested':a['tested'],'analytic_rejected':a['analytic_rejected'],'accepted':total},
                 accepted_mask_sha256=digest(paths[s['id']]))
        cells.append(c); certs[s['id']] = b['certificate']
        ws[s['id']] = [witness(mask,s['n'],s['prefix'],s['k'],s['timing'],A) for mask in b['examples'] for A in (2,3,4)]
    save(d/'CELLS.json',cells); save(d/'CERTIFICATES.json',certs); save(d/'WITNESSES.json',ws)
    (d/'TABLE.csv').write_text(canonical_table(cells)); (d/'REPORT.md').write_text(canonical_report(cells))
    save(d/'MANIFEST.json',manifest(d))
    checks = finalize(d,specs,paths)
    return {'validation':checks,'enumeration_seconds':seconds,'paths':paths}

def controls():
    clock('before complete controls'); compile_all()
    before = time.monotonic()
    histpath = GEN/'PHYSICAL_HISTOGRAMS.jsonl'
    with histpath.open('w') as f:
        r = subprocess.run([str(GEN/'physical_oracle')],stdout=f,stderr=subprocess.PIPE,text=True)
    assert r.returncode == 0, r.stderr
    physical = json.loads(r.stderr)
    hist = [json.loads(x) for x in histpath.read_text().splitlines()]
    specs = []; seen = set()
    for h in hist:
        key = (h['n'],h['k'],h['old'],h['target'])
        if key not in seen:
            seen.add(key); specs.append(spec('short_'+str(len(specs)),h['n'],0,h['k'],'OLD' if h['old'] else 'UPDATED',h['target']))
    a,paths,enumtime = enum(specs,GEN/'short_enum')
    answers = {}
    for s,x in zip(specs,a):
        b = solve(s['n'],0,s['k'],s['timing'],s['target'])
        assert all(x[q]==b[q] for q in ('poly','incidence','degree_incidence'))
        from audit import check_certificate
        assert check_certificate(s,b['certificate']) == (b['poly'],b['incidence'],b['degree_incidence'])
        answers[(s['n'],s['k'],int(s['timing']=='OLD'),s['target'])] = b['poly']
    for h in hist:
        poly = answers[(h['n'],h['k'],h['old'],h['target'])]
        norm = h['prehistories']*h['A']**h['n']
        assert h['hist'] == [c*(h['A']-1)**e*norm for e,c in enumerate(poly)]
    # Independently planted targets, generated only by physical registers.
    rng = random.Random(SEED); plants = []; truth = []
    for i in range(32):
        k = 1+i%8; tm = 'OLD' if i%2 else 'UPDATED'
        edits = sorted(rng.sample(range(25,50),1+i%3))
        target = physical_target(edits,49,k,tm)
        plants.append(spec(f'feasible_{i}',49,24,k,tm,target)); truth.append(True)
        # Impossible by causality, independently of clause construction: no
        # post-prefix edit can affect output position1 for either timing.
        plants.append(spec(f'impossible_{i}',49,24,k,tm,target|1)); truth.append(False)
    base = len(plants)
    for s in plants[:base]:
        # One-tick right shift is tested without presuming preserved feasibility.
        plants.append(spec(s['id']+'_shift',49,24,s['k'],s['timing'],(s['target']<<1)&((1<<49)-1)))
    plant = build(plants,GEN/'plants',GEN/'plant_masks')
    pc = json.loads((GEN/'plants'/'CELLS.json').read_text())
    assert [c['count']>0 for c in pc[:base]] == truth
    # Prefix controls, empty/clipped horizons, delayed forks, adjacent clusters.
    boundaries = 0; negatives = 0; prefix_specs = []
    for n in range(7):
        for p in range(n+1):
            for k in range(1,9):
                for tm in ('OLD','UPDATED'):
                    for edits in ([],[p+1] if p<n else [],list(range(p+1,n+1)),[n] if p<n else []):
                        target = physical_target(edits,n,k,tm)
                        prefix_specs.append(spec('boundary_'+str(len(prefix_specs)),n,p,k,tm,target))
                        for A in (2,3,4):
                            mask = sum(1<<(j-p-1) for j in edits)
                            w = witness(mask,n,p,k,tm,A)
                            check_witness(w,n,p,k,tm,target); boundaries += 1
    pa,_,_ = enum(prefix_specs,GEN/'boundary_masks')
    for s,x in zip(prefix_specs,pa):
        b=solve(s['n'],s['prefix'],s['k'],s['timing'],s['target'])
        assert all(x[q]==b[q] for q in ('poly','incidence','degree_incidence'))
    for A in (2,3,4):
        for k in range(1,9):
            pre = [0]*k; x = [1,0,1]; enc=encode(x,pre,A,'OLD')
            for kwargs in ({},{'final':enc['final'],'flush':(enc['flush']+1)%(A**k)}):
                try:decode(enc['outputs'],pre,A,'OLD',**kwargs)
                except ValueError:negatives += 1
                else:raise AssertionError('bad OLD boundary accepted')
            # The final input is genuinely invisible in N OLD outputs.
            other = encode(x[:-1]+[0],pre,A,'OLD')
            assert enc['outputs'] == other['outputs'] and enc['final'] != other['final']
    result = {'status':'PASS','physical':physical,'histogram_cells':len(hist),'distinct_short_cells':len(specs),
              'physical_seconds':time.monotonic()-before,'short_enum_seconds':enumtime,
              'feasible_plants':32,'independently_impossible_plants':32,'one_tick_shift_cells':base,
              'plant_validation':plant['validation'],'boundary_physical_cases':boundaries,
              'boundary_counter_cells':len(prefix_specs),'rejected_decoder_cases':negatives,'seed':SEED}
    save(ROOT/'CONTROLS.json',result); clock('checkpoint complete controls'); print(json.dumps(result))

def mutations(directory, specs):
    base=Path(directory); names=[]
    def run(name, change):
        d=GEN/'mutation'; shutil.rmtree(d,ignore_errors=True); shutil.copytree(base,d)
        change(d); save(d/'MANIFEST.json',manifest(d))
        try:finalize(d,specs)
        except (AssertionError,KeyError,ValueError,FileNotFoundError,TypeError):names.append(name)
        else:raise AssertionError('accepted mutation '+name)
    def edit_json(d,file,fn):
        v=json.loads((d/file).read_text());fn(v);save(d/file,v)
    # Every semantic mutation gets a valid recomputed manifest.
    run('count',lambda d:edit_json(d,'CELLS.json',lambda v:v[0].__setitem__('count',v[0]['count']+1)))
    run('polynomial',lambda d:edit_json(d,'CELLS.json',lambda v:v[0]['poly'].__setitem__(0,2)))
    run('timing',lambda d:edit_json(d,'CELLS.json',lambda v:v[0].__setitem__('timing','OLD')))
    run('missing_cell',lambda d:edit_json(d,'CELLS.json',lambda v:v.pop()))
    run('duplicate_cell',lambda d:edit_json(d,'CELLS.json',lambda v:v.append(v[0])))
    run('forced_positions',lambda d:edit_json(d,'CELLS.json',lambda v:v[0].__setitem__('forced_edits',[1])))
    run('multiplicity',lambda d:edit_json(d,'CELLS.json',lambda v:v[0]['right_strings'].__setitem__('4',2)))
    run('accounting',lambda d:edit_json(d,'CELLS.json',lambda v:v[0]['accounting'].__setitem__('tested',0)))
    run('witness',lambda d:edit_json(d,'WITNESSES.json',lambda v:v[specs[0]['id']][0]['right'].__setitem__(0,0)))
    run('certificate_edge',lambda d:edit_json(d,'CERTIFICATES.json',lambda v:v[specs[0]['id']]['edges'][0].pop()))
    empty_id = next(s['id'] for s in specs if s['target']&1)
    run('empty_certificate',lambda d:edit_json(d,'CERTIFICATES.json',lambda v:v[empty_id].__setitem__('output',48)))
    run('table',lambda d:(d/'TABLE.csv').write_text((d/'TABLE.csv').read_text()+'extra\n'))
    run('report',lambda d:(d/'REPORT.md').write_text('wrong report\n'))
    d=GEN/'mutation';shutil.rmtree(d);shutil.copytree(base,d);(d/'WITNESSES.json').unlink()
    try:validate(d,specs)
    except FileNotFoundError:names.append('missing_file')
    else:raise AssertionError('missing file accepted')
    # Comparator must reject valid-hash changed science too.
    d=GEN/'mutation';shutil.rmtree(d);shutil.copytree(base,d)
    edit_json(d,'CELLS.json',lambda v:v[0].__setitem__('count',-1));save(d/'MANIFEST.json',manifest(d))
    try:compare(base,d)
    except AssertionError:names.append('comparator')
    else:raise AssertionError('comparator accepted mutation')
    return names

def pilot():
    clock('before full-size rehearsal/pilot')
    assert json.loads((ROOT/'CONTROLS.json').read_text())['status']=='PASS'
    before=time.monotonic(); specs=[]
    for i,edits in enumerate(([],[25],[25,26,32],[25,33])):
        specs += family(physical_target(edits,49,3,'UPDATED'),'pilot'+str(i))
    specs += family(1,'pilot_impossible')
    a=build(specs,GEN/'pilot',GEN/'pilot_masks')
    b=build(specs,GEN/'pilot_clean',GEN/'pilot_clean_masks')
    equality=compare(GEN/'pilot',GEN/'pilot_clean')
    corruptions=mutations(GEN/'pilot',specs)
    duration=time.monotonic()-before; forecast=20*duration+30
    now=clock('checkpoint full-size rehearsal/pilot')
    assert forecast+RESERVE < now['remaining_seconds']
    result={'status':'PASS','validation':a['validation'],'clean_validation':b['validation'],
            'comparator':equality,'rejected_mutations':corruptions,'seconds':duration,
            'enum_seconds':a['enumeration_seconds'],'forecast_seconds':forecast,'reserve_seconds':RESERVE,
            'main_authorized':True}
    save(ROOT/'PILOT.json',result);print(json.dumps(result))

def freeze():
    clock('before freeze'); compile_all()
    names=['interval_enum.cpp','physical_oracle.cpp','registers.py','clauses.py','audit.py','study.py','PROTOCOL.md','THEORY.md']
    save(ROOT/'FREEZE.json',{'start_utc':START.isoformat(),'cap_seconds':CAP,'reserve_seconds':RESERVE,
                           'seed':SEED,'workers':1,'numerical_threads':1,'compiler':['clang++','-std=c++17','-O3','-DNDEBUG'],
                           'historical_summary_exposed':True,'historical_numeric_artifacts_opened':False,
                           'files':{n:{'sha256':digest(ROOT/n),'bytes':(ROOT/n).stat().st_size} for n in names}})
    clock('checkpoint freeze')

def check_freeze():
    f=json.loads((ROOT/'FREEZE.json').read_text())
    assert all(digest(ROOT/n)==v['sha256'] for n,v in f['files'].items())

def mainrun():
    clock('before target reconstruction');check_freeze()
    assert json.loads((ROOT/'CONTROLS.json').read_text())['status']=='PASS'
    pilot=json.loads((ROOT/'PILOT.json').read_text());assert pilot['main_authorized']
    specs=family(sum(1<<(j-1) for j in list(range(25,29))+list(range(33,37))),'main')
    save(ROOT/'SPECS.json',specs)
    before=time.monotonic();r=build(specs,ROOT,GEN/'main_masks')
    diagnostics=[]
    for s in specs:
        for A in (2,3,4):
            mask=sum(1<<(j-25) for j in list(range(25,29))+list(range(33,37)))
            w=witness(mask,49,24,s['k'],s['timing'],A)
            target=sum((a!=b)<<j for j,(a,b) in enumerate(zip(w['left_encoding']['outputs'],w['right_encoding']['outputs'])))
            check_witness(w,49,24,s['k'],s['timing'],target)
            diagnostics.append({'id':s['id'],'A':A,'target':target,'unequal_positions':[j+1 for j in range(49) if target>>j&1],
                                'matches':target==s['target']})
    save(ROOT/'DIAGNOSTIC.json',diagnostics)
    save(ROOT/'MAIN.json',dict(r,seconds=time.monotonic()-before))
    # This seal is written before any old CELLS/TABLE/DAG/witness access.
    save(ROOT/'SEAL.json',{'utc':datetime.now(timezone.utc).isoformat(),'prior_numeric_access':False,
                          'historical_summary_exposed':True,'artifacts':manifest(ROOT),
                          'diagnostic_sha256':digest(ROOT/'DIAGNOSTIC.json'),'freeze_sha256':digest(ROOT/'FREEZE.json')})
    clock('checkpoint target sealed');print(json.dumps(r['validation']))

def regenerate():
    clock('before clean regeneration');check_freeze()
    specs=json.loads((ROOT/'SPECS.json').read_text())
    result=build(specs,GEN/'clean_main',GEN/'clean_main_masks')
    result['comparison']=compare(ROOT,GEN/'clean_main')
    save(ROOT/'REGENERATION.json',result);clock('checkpoint clean regeneration');print(json.dumps(result['comparison']))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['freeze','controls','pilot','main','regenerate'])
    cmd=p.parse_args().stage
    {'freeze':freeze,'controls':controls,'pilot':pilot,'main':mainrun,'regenerate':regenerate}[cmd]()
