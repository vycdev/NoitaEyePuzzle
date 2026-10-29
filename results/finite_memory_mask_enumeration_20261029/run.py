"""Serial frozen study driver. Only owned-local artifacts and synthetic inputs."""
import argparse
import csv
import hashlib
import io
import json
import os
import random
import shutil
import subprocess
import sys
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

for name in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS',
             'VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS']:
    os.environ[name] = '1'
sys.dont_write_bytecode = True
import engine as E
import verify as V

ROOT = Path(__file__).resolve().parent
GEN = ROOT/'generated'
START = '2026-10-29T19:54:32Z'
START_NS = int(datetime.fromisoformat(START.replace('Z','+00:00')).timestamp())*10**9
CAP_NS = 10800*10**9
RESERVE_NS = 1200*10**9
SOURCES = ['PROTOCOL.md','THEORY.md','engine.py','verify.py','run.py','oracle.cpp']


def read(path):
    return json.loads(Path(path).read_text())


def pins(files):
    return {p.name: {'bytes': p.stat().st_size, 'sha256': hashlib.sha256(p.read_bytes()).hexdigest()}
            for p in files}


def freeze():
    assert not (ROOT/'FREEZE.json').exists(), 'freeze exists; do not silently replace'
    GEN.mkdir(exist_ok=True)
    now = time.time_ns()
    E.dump(ROOT/'CLOCK_ANCHOR.json', {'start': START, 'start_ns': START_NS,
                                    'monotonic_origin_ns': time.monotonic_ns()-(now-START_NS)})
    E.dump(ROOT/'FREEZE.json', {'source_pins': pins([ROOT/x for x in SOURCES]),
        'seed': E.SEED, 'ks': E.KS, 'timings': E.TIMINGS,
        'target': E.TARGET, 'prefix': E.PREFIX,
        'pilot_targets': E.artificial_targets(), 'forecast_multiplier': 20,
        'forecast_fixed_seconds': 30, 'integer_tolerance': 0,
        'compile': ['clang++','-O2','-std=c++17','oracle.cpp','-o','generated/oracle'],
        'start': START, 'cap_ns': CAP_NS, 'reserve_ns': RESERVE_NS})
    clock('freeze', 'before')
    subprocess.run(['clang++','-O2','-std=c++17',str(ROOT/'oracle.cpp'),'-o',str(GEN/'oracle')], check=True)
    clock('freeze', 'checkpoint')


def check_freeze():
    f = read(ROOT/'FREEZE.json')
    assert f['source_pins'] == pins([ROOT/x for x in SOURCES]), 'frozen code changed'
    assert f['seed'] == 281000000 and f['target'] == E.TARGET and f['prefix'] == 24
    assert f['ks'] == list(range(1,7)) and f['timings'] == ['updated','old']
    assert f['pilot_targets'] == json.loads(json.dumps(E.artificial_targets()))
    assert f['forecast_multiplier'] == 20 and f['integer_tolerance'] == 0
    assert f['start'] == START and f['cap_ns'] == CAP_NS and f['reserve_ns'] == RESERVE_NS


def clock(stage, phase):
    a = read(ROOT/'CLOCK_ANCHOR.json')
    wall, mono = time.time_ns(), time.monotonic_ns()
    charge = max(wall-START_NS, mono-a['monotonic_origin_ns'])
    assert charge < CAP_NS, 'hard time cap'
    if phase == 'before' and stage not in ['closeout','delivery']:
        assert charge < CAP_NS-RESERVE_NS, 'closeout reserve'
    record = {'stage': stage, 'phase': phase, 'utc_ns': wall,
              'utc': datetime.fromtimestamp(wall/10**9, timezone.utc).isoformat(),
              'monotonic_ns': mono, 'elapsed_ns': charge}
    with (ROOT/'CLOCK.jsonl').open('a') as out:
        out.write(json.dumps(record, sort_keys=True)+'\n')
    print(json.dumps(record), flush=True)
    return charge/10**9


def validate_clocks(records=None):
    a = read(ROOT/'CLOCK_ANCHOR.json')
    assert a['start'] == START and a['start_ns'] == START_NS
    if records is None:
        records = [json.loads(x) for x in (ROOT/'CLOCK.jsonl').read_text().splitlines()]
    previous = -1
    for z in records:
        assert z['utc'] == datetime.fromtimestamp(z['utc_ns']/10**9, timezone.utc).isoformat()
        charge = max(z['utc_ns']-START_NS, z['monotonic_ns']-a['monotonic_origin_ns'])
        assert z['elapsed_ns'] == charge and previous <= charge < CAP_NS
        previous = charge
    return len(records)


def controls():
    counts = Counter()
    begin = time.monotonic()
    proc = subprocess.run([str(GEN/'oracle'),str(GEN/'PHYSICAL.csv')], capture_output=True, text=True, check=True)
    physical = json.loads(proc.stdout)
    # Independent physical histograms, normalized over every fixed left and prehistory.
    physical_rows = {}
    with (GEN/'PHYSICAL.csv').open() as src:
        for r in csv.DictReader(src):
            key = int(r['A']),int(r['n']),int(r['k']),r['timing'],int(r['output_equal_mask'])
            physical_rows[key] = list(map(int,r['weighted_polynomial'].split(';')))
    for a in [2,3]:
        for n in range(9 if a == 2 else 5):
            for k in E.KS:
                for timing in E.TIMINGS:
                    for output in range(1<<n):
                        target = [bool(output>>t&1) for t in range(n)]
                        d,s = E.cell(target,k,timing,0)
                        q = V.independent_counts(target,k,timing,0)
                        assert s['polynomial'] == q['polynomial']
                        weighted = [c*(a-1)**e for e,c in enumerate(s['polynomial'])]
                        assert weighted == physical_rows.get((a,n,k,timing,output),[0]*(n+1))
                        counts['physical_histogram_cells'] += 1
    # Exhaust short binary edit masks for every copied-prefix length; all requested
    # output masks include independently checked empty languages.
    for n in range(9):
        for prefix in range(n+1):
            for k in E.KS:
                for timing in E.TIMINGS:
                    brute = {}
                    for bitsint in range(1<<max(0,n-prefix)):
                        bits = [0]*prefix+[int(bitsint>>j&1) for j in range(n-prefix)]
                        target = tuple(V.window_outputs(bits,k,timing))
                        if target not in brute:
                            brute[target] = ([0]*(n+1),[0]*n)
                        poly,inc = brute[target]
                        poly[sum(bits)] += 1
                        for t,b in enumerate(bits):
                            inc[t] += b
                        counts['short_edit_masks'] += 1
                    for mask in range(1<<n):
                        target = [bool(mask>>t&1) for t in range(n)]
                        d,s = E.cell(target,k,timing,prefix)
                        q = V.independent_counts(target,k,timing,prefix)
                        poly,inc = brute.get(tuple(target),([0]*(n+1),[0]*n))
                        assert s['polynomial'] == q['polynomial'] == poly
                        assert s['edit_incidence'] == q['edit_incidence'] == inc
                        z = V.dag_traversal(d,target,k,timing,prefix)
                        assert z['polynomial'] == poly and z['edit_incidence'] == inc
                        if not sum(poly):
                            assert q['certificate'] is not None
                        counts['short_full_cells'] += 1
    rng = random.Random(281000000)
    plants = []
    for i in range(64):
        k,timing,n = 1+i%6,E.TIMINGS[(i//6)%2],1+rng.randrange(64)
        prefix = rng.randrange(min(24,n)+1)
        bits = [0]*prefix+[rng.randrange(2) for _ in range(n-prefix)]
        target = V.window_outputs(bits,k,timing)
        d,s = E.cell(target,k,timing,prefix)
        q = V.independent_counts(target,k,timing,prefix)
        assert s['total'] > 0 and s['polynomial'] == q['polynomial']
        assert V.dag_traversal(d,target,k,timing,prefix)['polynomial'] == q['polynomial']
        for a in [2,3]:
            w = E.physical_witness(bits,k,timing,a)
            V.witness_check(w,target,k,timing,prefix)
        impossible = target[:]
        impossible[0] = False
        d0,s0 = E.cell(impossible,k,timing,max(1,prefix))
        q0 = V.independent_counts(impossible,k,timing,max(1,prefix))
        assert s0['total'] == q0['total'] == 0 and q0['certificate'] is not None
        assert sum(V.dag_traversal(d0,impossible,k,timing,max(1,prefix))['polynomial']) == 0
        plants.append({'k':k,'timing':timing,'n':n,'prefix':prefix,'bits':bits,
                       'target':target,'impossible':impossible,'certificate':q0['certificate']})
    E.dump(GEN/'PLANTS.json',plants)
    counts['feasible_plants'] = counts['impossible_plants'] = 64
    # Explicit boundaries, healing and one-tick shift, including clipped final edits.
    for k in E.KS:
        for n in [0,1,k,k+1,2*k+3]:
            for edits in [[],[1],[n],[1,2],[1,k+1]]:
                bits=[int(t in edits) for t in range(1,n+1)]
                up,old = [V.window_outputs(bits,k,t) for t in E.TIMINGS]
                assert old == ([True]+up[:-1] if n else [])
                for timing,target in zip(E.TIMINGS,[up,old]):
                    for a in [2,3]:
                        V.witness_check(E.physical_witness(bits,k,timing,a),target,k,timing,0)
                        counts['boundary_physical_cases'] += 1
        bits=[1]+[0]*(k+1)
        assert V.window_outputs(bits,k,'updated') == [False]*k+[True]*2
        assert V.window_outputs(bits,k,'old') == [True]+[False]*k+[True]
    # Decoder rejects missing boundary information and corrupted labels/final states.
    rejected=0
    for k in E.KS:
        for timing in E.TIMINGS:
            initial=[0]*k;text=[1,0,1,1]
            out,final,_=E.encode(text,initial,2,timing)
            bad=out[:];bad[0]=2**k
            try: E.decode(bad,initial,2,timing,final=final)
            except ValueError: rejected+=1
            else: raise AssertionError('invalid label accepted')
            wrong=final[:];wrong[-1]^=1
            try: E.decode(out,initial,2,timing,final=wrong,flush=E.label(final,2) if timing=='old' else None)
            except ValueError: rejected+=1
            else: raise AssertionError('wrong final accepted')
            if timing=='old':
                try: E.decode(out,initial,2,timing)
                except ValueError: rejected+=1
                else: raise AssertionError('missing old flush accepted')
    counts['decoder_corruptions_rejected']=rejected
    receipt={'status':'PASS','counts':dict(counts),'physical':physical,
             'seconds':time.monotonic()-begin,'exact_integer_checks':True}
    E.dump(ROOT/'CONTROLS.json',receipt)
    print(json.dumps(receipt),flush=True)


def table(rows):
    out=io.StringIO()
    writer=csv.writer(out,lineterminator='\n')
    fields=['id','k','timing','status','total','minimum_edits','maximum_edits',
            'polynomial','forced_edits','optional_edits','right_string_counts',
            'iid_uniform_right_probabilities','dag_nodes','dag_edges']
    writer.writerow(fields)
    for r in rows:
        writer.writerow([json.dumps(r[f],sort_keys=True) if isinstance(r[f],(dict,list)) else r[f] for f in fields])
    return out.getvalue()


def brief(rows):
    lines=['# Exact deterministic toy enumeration','','|Cell|Status|Masks|Edits|Polynomial|',
           '|---|---|---|---|---|']
    for r in rows:
        p=' + '.join(f'{c}z^{e}' for e,c in enumerate(r['polynomial']) if c) or '0'
        lines.append(f"|{r['id']}|{r['status']}|{r['total']}|{r['minimum_edits']}..{r['maximum_edits']}|{p}|")
    return '\n'.join(lines)+'\n'


def bundle_metadata(targets):
    return {'start':START,'cap_ns':CAP_NS,'reserve_ns':RESERVE_NS,'ks':list(range(1,7)),
            'timings':['updated','old'],'seed':281000000,'targets':json.loads(json.dumps(targets)),
            'source_freeze_sha256':hashlib.sha256((ROOT/'FREEZE.json').read_bytes()).hexdigest()}


def hash_dataset(directory):
    root=Path(directory)
    E.dump(root/'MANIFEST.json',pins(sorted(p for p in root.iterdir() if p.name!='MANIFEST.json')))


def build(directory,targets):
    rows=E.export_dataset(directory,targets)
    root=Path(directory)
    for r in rows:
        q=V.independent_counts(r['target'],r['k'],r['timing'],r['prefix'])
        E.dump(root/(r['id']+'.certificate.json'),q['certificate'])
    (root/'TABLE.csv').write_text(table(rows))
    (root/'REPORT.md').write_text(brief(rows))
    E.dump(root/'BUNDLE.json',bundle_metadata(targets))
    hash_dataset(root)
    return rows


def finalize(directory,targets):
    check_freeze()
    root=Path(directory)
    assert read(root/'MANIFEST.json') == pins(sorted(p for p in root.iterdir() if p.name!='MANIFEST.json'))
    assert read(root/'BUNDLE.json') == bundle_metadata(targets)
    receipt=V.validate_dataset(root,targets)
    rows=read(root/'CELLS.json')
    assert (root/'TABLE.csv').read_text() == table(rows)
    assert (root/'REPORT.md').read_text() == brief(rows)
    allowed={'BUNDLE.json','TABLE.csv','REPORT.md','MANIFEST.json','CELLS.json'}
    for r in rows:
        allowed |= {r['id']+'.dag.json',r['id']+'.certificate.json',*r['witness_files']}
    assert {p.name for p in root.iterdir()} == allowed
    return receipt


def mutations(directory,targets):
    src=Path(directory)
    dest=GEN/'mutation'
    if dest.exists(): shutil.rmtree(dest)
    mutations=['clock','memory','count','polynomial','witness','missing-cell','duplicate-cell',
               'dag-transition','forced-position','certificate','timing','report','missing-file']
    rejected=[]
    for mutation in mutations:
        if dest.exists(): shutil.rmtree(dest)
        shutil.copytree(src,dest)
        rows=read(dest/'CELLS.json')
        feasible=next(r for r in rows if r['status']=='FEASIBLE' and r['witness_files'])
        empty=next(r for r in rows if r['status']=='IMPOSSIBLE')
        if mutation in ['clock','memory']:
            meta=read(dest/'BUNDLE.json')
            if mutation=='clock': meta['cap_ns']+=1
            else: meta['ks'][-1]=7
            E.dump(dest/'BUNDLE.json',meta)
        elif mutation=='count': rows[0]['total']+=1
        elif mutation=='polynomial': rows[0]['polynomial'][0]+=1
        elif mutation=='missing-cell': rows.pop()
        elif mutation=='duplicate-cell': rows[-1]=rows[0]
        elif mutation=='forced-position': feasible['forced_edits']=[999]
        elif mutation=='timing': feasible['timing']='old' if feasible['timing']=='updated' else 'updated'
        elif mutation=='witness':
            path=dest/feasible['witness_files'][0]
            packet=read(path);packet[0]['left_outputs'][0]^=1;E.dump(path,packet)
        elif mutation=='dag-transition':
            path=dest/(feasible['id']+'.dag.json')
            d=read(path);d['accepting'][d['root']][0][0]^=1;E.dump(path,d)
        elif mutation=='certificate':
            E.dump(dest/(empty['id']+'.certificate.json'),{'kind':'forged-empty-proof'})
        elif mutation=='report':
            (dest/'REPORT.md').write_text((dest/'REPORT.md').read_text()+'forged scientific conclusion\n')
        elif mutation=='missing-file': (dest/(rows[-1]['id']+'.dag.json')).unlink()
        E.dump(dest/'CELLS.json',rows)
        hash_dataset(dest)  # All semantic corruptions get internally valid SHA256 manifests.
        try: finalize(dest,targets)
        except (AssertionError,KeyError,ValueError,FileNotFoundError): rejected.append(mutation)
        else: raise AssertionError('mutation accepted: '+mutation)
    records=[json.loads(x) for x in (ROOT/'CLOCK.jsonl').read_text().splitlines()]
    records[-1]['elapsed_ns']+=1
    try: validate_clocks(records)
    except AssertionError: rejected.append('elapsed-clock')
    else: raise AssertionError('corrupt elapsed clock accepted')
    shutil.rmtree(dest)
    return rejected


def pilot():
    assert read(ROOT/'CONTROLS.json')['status']=='PASS'
    begin=time.monotonic()
    targets=E.artificial_targets()
    primary=GEN/'pilot'
    replay=GEN/'pilot_clean'
    rows=build(primary,targets)
    receipts=finalize(primary,targets)
    build(replay,targets)
    replay_receipts=finalize(replay,targets)
    assert read(primary/'MANIFEST.json') == read(replay/'MANIFEST.json')
    assert receipts == replay_receipts
    rejected=mutations(primary,targets)
    duration=time.monotonic()-begin
    elapsed=clock('pilot','forecast')
    forecast=20*duration+30
    assert elapsed+forecast+1200<10800
    receipt={'status':'PASS','cells':len(rows),'feasible':sum(r['total']>0 for r in rows),
             'impossible':sum(r['total']==0 for r in rows),'clean_regeneration':'IDENTICAL',
             'mutations_rejected':rejected,'seconds':duration,'forecast_seconds':forecast,
             'forecast_multiplier':20,'closeout_reserve_seconds':1200,
             'main_authorized_by_checks':True,'validation':receipts}
    E.dump(ROOT/'PILOT.json',receipt)
    print(json.dumps({k:v for k,v in receipt.items() if k!='validation'}),flush=True)


def main_run():
    assert read(ROOT/'CONTROLS.json')['status']==read(ROOT/'PILOT.json')['status']=='PASS'
    elapsed=clock('main','forecast')
    assert elapsed+read(ROOT/'PILOT.json')['forecast_seconds']+1200<10800
    targets=[('quoted49',E.TARGET,24)]
    rows=build(GEN/'main',targets)
    first=finalize(GEN/'main',targets)
    build(GEN/'main_clean',targets)
    second=finalize(GEN/'main_clean',targets)
    assert read(GEN/'main'/'MANIFEST.json')==read(GEN/'main_clean'/'MANIFEST.json')
    assert first==second
    # Diagnostic is fixed beforehand, and is evaluated after the target enumeration.
    bits=[int(t in list(range(25,29))+list(range(33,37))) for t in range(1,50)]
    diagnostics=[]
    for k in E.KS:
        for timing in E.TIMINGS:
            observed=V.window_outputs(bits,k,timing)
            for a in [2,3]:
                V.witness_check(E.physical_witness(bits,k,timing,a),observed,k,timing,24)
            diagnostics.append({'k':k,'timing':timing,'edits':[t+1 for t,b in enumerate(bits) if b],
                                'matches_target':observed==E.TARGET,'output_mask':observed})
    E.dump(ROOT/'CELLS.json',rows)
    (ROOT/'TABLE.csv').write_text(table(rows))
    E.dump(ROOT/'DIAGNOSTIC.json',diagnostics)
    E.dump(ROOT/'VALIDATION.json',{'status':'PASS','cells':len(rows),
        'feasible':sum(r['total']>0 for r in rows),'impossible':sum(r['total']==0 for r in rows),
        'unknown':0,'clean_regeneration':'IDENTICAL','all_cells':first,
        'full_accepting_DAG_recursively_checked':True,'physical_witnesses_both_alphabets':True})
    print(table(rows),flush=True)


def audit():
    for targets,directory in [(E.artificial_targets(),'pilot'),([('quoted49',E.TARGET,24)],'main')]:
        finalize(GEN/directory,targets)
        finalize(GEN/(directory+'_clean'),targets)
        assert read(GEN/directory/'MANIFEST.json')==read(GEN/(directory+'_clean')/'MANIFEST.json')
    assert read(ROOT/'CELLS.json')==read(GEN/'main'/'CELLS.json')
    assert (ROOT/'TABLE.csv').read_text()==(GEN/'main'/'TABLE.csv').read_text()
    validate_clocks()
    print('PASS frozen-source, complete datasets, independent counts, witnesses, clocks and clean regeneration')


def manifest():
    # No path discovery outside this owned generated root.
    files=sorted(p for p in GEN.rglob('*') if p.is_file())
    E.dump(ROOT/'GENERATED_MANIFEST.json',{
        'files':{str(p.relative_to(ROOT)):{'bytes':p.stat().st_size,
                'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in files},
        'total_bytes':sum(p.stat().st_size for p in files),
        'regenerate':'See REPRODUCE.md; serial freeze -> controls -> pilot -> main -> audit -> manifest.'})


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=['freeze','controls','pilot','main','audit','manifest','closeout','delivery'])
    args=parser.parse_args()
    if args.stage=='freeze': freeze()
    else:
        check_freeze()
        clock(args.stage,'before')
        if args.stage in ['closeout','delivery']: validate_clocks()
        else: {'controls':controls,'pilot':pilot,'main':main_run,'audit':audit,'manifest':manifest}[args.stage]()
        clock(args.stage,'checkpoint')
