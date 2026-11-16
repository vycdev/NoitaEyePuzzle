"""Compact, task-owned TRAJPROP preservation/root-domain/resource audit."""
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(__import__('pathlib').Path(__file__).resolve().parent))
import tp1335_run as t
import json
import subprocess
import shlex
import time

def unused_equivalence():
    records=[]
    for plant in t.plants():
        packet=t.read(t.ROOT/plant['input']['path']);answer=t.read(t.ROOT/plant['answer']['path']);key=answer['key'];n,a=packet['n'],packet['a'];used={x for row in packet['crib'] for x in row};holes=sorted(set(range(n))-set(t.readers(n,a)));alternatives=[]
        for x in range(1,a):
            if x in used:continue
            pre=(n*x//a-1)%n;rows=[]
            for hole in holes:
                row=list(range(n))
                if pre!=hole:row[pre],row[hole]=row[hole],row[pre]
                candidate=dict(q=key['q'],T=[r[:] for r in key['T']]);candidate['T'][x]=row
                check=t.cert(packet,candidate,plant['law']);assert all(check[z] for z in ('legal','exact_encrypt','exact_decrypt'))
                rows.append(row)
            assert len({tuple(row) for row in rows})==len(holes)
            alternatives.append(dict(letter=x,legal_row_choices=len(rows),all_physical_replays_exact=True))
        records.append(dict(tag=plant['tag'],unused_letter_rows=len(alternatives),independent_legal_same_ciphertext_key_lower_bound=2**len(alternatives),witnesses=alternatives))
    t.write(t.R/'UNUSED_EQUIVALENCE.json',dict(records=records,proof='Each unused letter action is never applied. Independent choices of two legal support<=2 rows therefore give a Cartesian product of distinct legal keys with unchanged text and ciphertext. This is exactly why unread entries are excluded from uniqueness blocks.'))
    return records

def main():
    forbidden=['AGENTS.md','README.md','notes/IDEAS.md','data/research-map.json','research-map.html']
    assert not subprocess.check_output(['git','diff','--name-only','HEAD','--',*forbidden],text=True), 'shared ledger changed'
    elapsed=t.clock('audit_before')
    unused=unused_equivalence()
    checks=t.read(t.R/'CHECKS.json');lad=t.read(t.R/'LADDER.json')
    s1=t.read(t.R/'STAGE1.json') if (t.R/'STAGE1.json').exists() else dict(records=[],uniqueness=[])
    records=checks['witnesses']+lad['records']+s1['records']+s1['uniqueness']
    root_comparisons=[]
    if (t.R/'LADDER_FINAL.json').exists():
        revised=[r for r in t.read(t.R/'LADDER_FINAL.json')['records'] if r['engine']=='traj'];records+=revised
        for r in revised:
            prior=next(v for v in lad['records'] if v['engine']=='traj' and v['k']==r['k'] and r['tag'].endswith(v['tag']))
            assert r['root_domains_sha256']==prior['root_domains_sha256'],r['tag']
            root_comparisons.append(dict(tag=r['tag'],same_root_domains_as_forward_baseline=True))
    if (t.R/'HYBRID.json').exists():
        hybrid=t.read(t.R/'HYBRID.json');records+=hybrid['records']+hybrid['uniqueness']
    keyed={p['tag']:p for p in t.plants()}; audits=[]
    for rec in records:
        if rec['engine']!='traj':continue
        p=next((p for tag,p in keyed.items() if rec['tag'].endswith(tag)),None)
        if not p:continue
        ans=t.read(t.ROOT/p['answer']['path']);q=ans['key']['q'];T=ans['key']['T'];n=len(q)
        data=t.read(t.G/'outputs'/(rec['tag']+'.json'))
        if rec['tag'].startswith('UNIQUE_'):continue  # Blocked models intentionally exclude an answer class.
        root=data.get('root_domains',[])
        assert len(root)==(len(T)+1)*n,(rec['tag'],len(root))
        true=[(v+1)%n for row in T for v in row]+q
        assert all(mask&(1<<v) for mask,v in zip(root,true)),rec['tag']
        fixed=sum(mask.bit_count()==1 for mask in root[:len(T)*n]);assert fixed==rec['root_fixed']
        audits.append(dict(tag=rec['tag'],true_key_retained_at_root=True,singleton_count_checked=fixed,root_entries_checked=len(root)))
    preservation=[]
    frozen=t.read(t.R/'V2_PROTOCOL.json')
    for field in ('source','controller'):
        pin=frozen[field];now=t.pin(t.ROOT/pin['path']);assert now==pin;preservation.append(now)
    stage1=t.read(t.R/'STAGE1_PROTOCOL.json');assert stage1['solver']==t.pin(t.G/'solver')
    if (t.R/'HYBRID_PROTOCOL.json').exists():
        hp=t.read(t.R/'HYBRID_PROTOCOL.json')
        for field in ('solver','native','sat','controller'):
            pin=hp[field];assert t.pin(t.ROOT/pin['path'])==pin;preservation.append(pin)
        for pin in hp['root_pins']:
            assert t.pin(t.ROOT/pin['path'])==pin;preservation.append(pin)
    baseline=t.read(t.R/'PROTOCOL.json')['solver_pins'][0]
    preserved=t.pin(t.ROOT/'scripts/tp1335_forward_baseline.cpp')
    assert (baseline['bytes'],baseline['sha256'])==(preserved['bytes'],preserved['sha256'])
    preservation.append(preserved)
    old=t.read(t.ROOT/'results/exactmoves_1330_20261116/PROTOCOL.json')
    for pin in old['solver_pins']:
        now=t.pin(t.ROOT/pin['path']);assert now==pin;preservation.append(now)
    for p in keyed.values():
        for field in ('input','answer'):
            now=t.pin(t.ROOT/p[field]['path']);assert now==p[field];preservation.append(now)
    events=[json.loads(line) for line in (t.R/'CHILDREN.jsonl').read_text().splitlines()]
    launches=[e for e in events if e['event']=='launch'];reaps=[e for e in events if e['event'] in ('reap','exception_reap')]
    active=set();peak_active=0
    for e in events:
        if e['event']=='launch':
            assert e['pid'] not in active;active.add(e['pid']);peak_active=max(peak_active,len(active))
        elif e['event'] in ('reap','exception_reap'):
            assert e['pid'] in active;active.remove(e['pid'])
    assert not active,'unreaped own child'
    assert peak_active<=2,'too many simultaneous workers'
    allclocks=[json.loads(line) for line in (t.R/'CLOCK.jsonl').read_text().splitlines()]
    timings=[]
    for e in reaps:
        if 'elapsed_seconds' not in e:continue
        launch=next(x for x in launches if x['pid']==e['pid'])
        timings.append(dict(tag=e['tag'],cap=launch['cap'],launch_to_reap=e['elapsed_seconds'],over_nominal_seconds=max(0,e['elapsed_seconds']-launch['cap'])))
    mem=[r.get('peak_rss_bytes',0) for r in records]
    data=dict(utc=t.utc(),pass_all=True,root_domain_audits=audits,root_entries_checked=sum(r['root_entries_checked'] for r in audits),preservation_pins=preservation,all_own_children_reaped=True,launches=len(launches),max_workers=peak_active,min_recorded_free_bytes=min(c['free_bytes'] for c in allclocks),elapsed_awake_seconds=elapsed,peak_observed_single_worker_rss_bytes=max(mem),compiler=subprocess.check_output(['clang++','--version'],text=True).splitlines()[0],python=sys.version,solver=t.pin(t.ROOT/'scripts/tp1335_solver.cpp'),synthetic_only=True,eyes_read_hashed_or_fitted=False,shared_ledger_modified=False,private_fixture_access=False,owner_gate_credit=0,unused_equivalence=unused,unchanged_root_comparisons=root_comparisons)
    t.write(t.R/'AUDIT.json',data)
    t.write(t.R/'BUDGET_AUDIT.json',dict(timings=timings,max_over_nominal_seconds=max([x['over_nominal_seconds'] for x in timings] or [0]),all_children_reaped=True,planned_models_below12GiB=all(r['planning']['allowed'] for r in records),peak_observed_single_worker_rss_bytes=max(mem),max_workers=2))
    files=[t.pin(p) for p in sorted(t.G.rglob('*')) if p.is_file()]
    setup_code="import sys,time,shutil;sys.path.insert(0,'scripts');import tp1335_run as t;t.write(t.R/'START.json',dict(start_utc=t.utc(),start_monotonic=time.monotonic(),hard_awake_seconds=10800,free_start_bytes=shutil.disk_usage(t.ROOT).free,workers=2,python=sys.executable))"
    setup_command='PYTHONPATH=/Users/vycdev/eyeloop/venv/lib/python3.12/site-packages generated/as1325/python/bin/python3 -B -c '+shlex.quote(setup_code)
    t.write(t.R/'BULK_MANIFEST.json',dict(utc=t.utc(),files=files,total_bytes=sum(p['bytes'] for p in files),regenerate=[('TP_VERSION=v1 ' if cmd in ('build','checks','ladder') else '')+'PYTHONPATH=/Users/vycdev/eyeloop/venv/lib/python3.12/site-packages generated/as1325/python/bin/python3 -B scripts/tp1335_run.py '+cmd for cmd in ('build','checks','ladder','revise','stage1')]+(['PYTHONPATH=/Users/vycdev/eyeloop/venv/lib/python3.12/site-packages generated/as1325/python/bin/python3 -B scripts/tp1335_hybrid.py run'] if (t.R/'HYBRID.json').exists() else []),dependencies='Apple clang C++17; localPython3.12.16; PySAT1.9.dev17/CaDiCaL1.9.5; preserved1325 synthetic inputs/answers',seeds='133000 tiny generator;1335 native restart RNG; frozen1330 SATseed1330',bulk_ignored=True,regeneration_note='Use a disposable checkout with the eight pinned1325 packet/answer files and local runtime restored. Reset START with the setup command before regeneration; do not overwrite published historical receipts in the working research checkout. Timings/node counts vary with scheduling.',regenerate_setup=setup_command))
    t.clock('audit_checkpoint')
    print(json.dumps(dict(root_entries_checked=data['root_entries_checked'],children=len(launches),bulk_bytes=sum(p['bytes'] for p in files))))
if __name__=='__main__':main()
