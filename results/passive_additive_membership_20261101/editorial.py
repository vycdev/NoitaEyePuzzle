"""Delivery-only extraction from sealed streams; no new scientific construction."""
import os,sys,signal,faulthandler,json,hashlib
from pathlib import Path
from fractions import Fraction
D=Path(__file__).resolve().parent
os.environ.update(TMPDIR=str(D/'generated/tmp'),XDG_CACHE_HOME=str(D/'generated/cache'))
for timer in (signal.ITIMER_REAL,signal.ITIMER_VIRTUAL,signal.ITIMER_PROF): signal.setitimer(timer,0)
faulthandler.enable(); print('ENTRY editorial sealed-output extraction',flush=True)
def read(p): return json.loads((D/p).read_text())
def write(p,x): (D/p).write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
r=read('generated/main_a/report.json'); controls=read('CONTROLS.json')
out={'status':'PASSIVE_MEMBERSHIP_LIMIT_COMPLETE','catalogue_rows':len(r['physical']['rows']),
     'source_events':sum(len(x['spec'][5]) for x in r['physical']['rows']),
     'epsilon':sum(not x['spec'][5] for x in r['physical']['rows']),
     'finite_tables':len(r['law']),'equal_finite_tables':sum(all(c[1]==c[2] for c in t['cells']) for t in r['law']),
     'kernel_tables':len(r['kernel']),'equal_kernel_tables':sum(t['equal_states']==t['key'][0] for t in r['kernel']),
     'controls':len(controls['routes']),'lawful_controls':sum(x['expected_accept'] for x in controls['routes']),
     'fault_controls':sum(not x['expected_accept'] for x in controls['routes']),
     'interface_only_faults':[x['label'] for x in controls['routes'] if 'INTERFACE_EXCEPTION' in x['consumer']['errors']],
     'declared_01_distinct_mass_differences':[],'mutants':{},'qualification':'One author; shared recipes/schema/parser; bounds are conservative paid loop bounds, not exact observed counters.'}
for n,a in [(5,3),(83,27),(83,30)]:
    for nm in (0,1):
        row=next(x for x in r['physical']['rows'] if x['spec']==[n,a,nm,'ADD','distinct',[0,1]])
        table=next(x for x in r['law'] if x['key']==[n,a,nm,'distinct',2])
        atom=next(x for x in table['cells'] if x[0]==row['wire'])
        delta=Fraction(atom[1])-Fraction(atom[2])
        out['declared_01_distinct_mass_differences'].append(dict(N=n,A=a,name=nm,wire=atom[0],ADD=atom[1],SWAP=atom[2],difference=str(delta)))
for tag in ('mutant1','mutant2'):
    v=read(tag.upper()+'.json')['consumer']; mr=read('generated/'+tag+'/report.json')
    out['mutants'][tag]=dict(rows=v['rows'],physical_source_changed=v['errors']['PHYSICAL_WIRE'],unchanged=v['rows']-v['errors']['PHYSICAL_WIRE'],
        epsilon=v['epsilon'],atom_mass_errors=v['errors']['ATOM_MASS_OR_SUPPORT'],kernel_mass_rows=v['errors']['KERNEL_MASS_ROW'],
        all_uniform_tied_tables_equal=all(all(c[1]==c[2] for c in t['cells']) for t in mr['law'] if t['key'][3] in ('uniform','tied')),
        full_report_semantic_completion=v['complete'])
write('RESULTS.json',out)
# Preserve exact original objects/pins without consulting any external input.
f=read('FREEZE.json')
checks={p:hashlib.sha256((D/p).read_bytes()).hexdigest()==h for p,h in f['sha256'].items()}
write('EDITORIAL_PIN_CHECK.json',dict(unchanged_all=all(checks.values()),files=checks,original_commit=f['original_commit']))
print(json.dumps(out,indent=2))
