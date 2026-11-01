"""Delivery-only extraction from already sealed independent production output.

No new domain, fitting, selection threshold or scientific algorithm. Preserve
bulk, all failed-attempt artifacts and exact reproducibility metadata.
"""
import json,hashlib,sys,time,resource,datetime
from pathlib import Path
import independent,chain
D=Path(__file__).resolve().parent
def utc(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def usage():
    x=resource.getrusage(resource.RUSAGE_SELF); return x.ru_utime+x.ru_stime
start=usage(); wanted={('P','ALT'),('ER','ANY'),('RL22','ANY'),('S049','G69'),('S097','G69'),('S017','G00')}
selected={}; reachable_example=None; rev_joint_mergers=0; no00={'reversible_rows':0,'aliases':0,'padding_fibres':0}
for line in (D/'generated/main/B/SEMANTIC.jsonl').open():
    o=json.loads(line)
    if (o['id'],o['gid']) in wanted: selected[o['id'],o['gid']]=o
    if o['reversible']:
        for r in o['rows']:
            if r['joint'] and 'w' in r['m']:
                rev_joint_mergers+=1
                if reachable_example is None: reachable_example=(o,r)
        if o['id'].startswith('S') and o['gid']=='G64':
            no00['reversible_rows']+=len(o['rows']); no00['aliases']+=sum(r['r'] and not r['u'] for r in o['rows']); no00['padding_fibres']+=sum(bool(x) for x in o['padding'])

def packet(o,r):
    p={'machine':o['id'],'grammar':o['gid'],'T':o['T'],'E':o['E'],'G':o['G'],'reset':o['reset'],'row':r,'traces':{}}
    for field in ('ud','d','m','sm','um'):
        if 'w' not in r[field]: continue
        G=[[0]*len(o['T'][0])] if field=='ud' else o['G']; g=0 if field=='ud' else r['g']
        traces=[]
        for s in (r['s'],r['t']):
            state,grammar,outputs=independent.physical(o['T'],o['E'],G,s,g,r[field]['w'])
            traces.append({'origin':[s,g],'word':r[field]['w'],'outputs':outputs,'target':[state,grammar]})
        p['traces'][field]=traces
    p['reset_histories']=[]
    for h in r['h']:
        if h is None: p['reset_histories'].append(None); continue
        s,g,out=independent.physical(o['T'],o['E'],o['G'],o['reset'],0,h)
        p['reset_histories'].append({'word':h,'outputs':out,'target':[s,g]})
    return p

def get(mid,gid,g,s,t):
    o=selected[mid,gid]; r=next(r for r in o['rows'] if (r['g'],r['s'],r['t'])==(g,s,t)); return packet(o,r)
witnesses={'P_legal_full_alias':get('P','ALT',0,0,2),'P_actual_phase1':get('P','ALT',1,0,2),
    'ER_inaccessible_universal_merger':get('ER','ANY',0,0,4),'ER_reachable_no_merger':get('ER','ANY',0,0,1),
    'RL_reachable_silent_erasure':get('RL22','ANY',0,2,1),'cross_fibre_cancellation_counterexample':get('S049','G69',0,0,1),
    'epsilon_only_vacuity':get('S017','G00',0,0,1),'reachable_reversible_relative_merger':packet(*reachable_example) if reachable_example else None,
    'reachable_nonempty_tail_counterexample':get('S097','G69',0,0,1)}
(D/'WITNESSES.json').write_text(chain.canonical(witnesses)+'\n')
(D/'DERIVED_SUMMARY.json').write_text(chain.canonical({'utc':utc(),'reversible_joint_relative_merger_rows':rev_joint_mergers,'no00_grammar':no00,'scope':'derived only from sealed frozen domain; witness selection is lexicographic, not new population or sensitivity credit'})+'\n')
main=json.loads((D/'MAIN.json').read_text())
for route in ('A','B'):
    (D/f'MAIN_{route}_PRECOMPARE_SEAL.json').write_bytes((D/f'generated/main/{route}/PRECOMPARE_SEAL.json').read_bytes())
files=[]
for p in sorted((D/'generated').rglob('*')):
    if not p.is_file(): continue
    h=hashlib.sha256()
    with p.open('rb') as f:
        while block:=f.read(1024*1024): h.update(block)
    files.append({'path':str(p.relative_to(D)),'bytes':p.stat().st_size,'sha256':h.hexdigest()})
manifest={'utc':utc(),'files':files,'total_bytes':sum(f['bytes'] for f in files),'dependencies':'Python3.12 standard library; unchanged754 bootstrap; no packages installed; no seeds',
 'regeneration':'In a fresh task directory or after archiving generated outputs, run the exact absolute bootstrap+entry commands for prepare, runtime controls (original Git79773908 reproduces failed attempt), resealed controls, pilot, main, then deliver.py. The source Git hashes in PREOUTCOME_COMMIT/PREPILOT_RESEAL preserve both versions. Do not overwrite preserved attempt directories.',
 'command_prefix':'/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/prefix_acceptance_normalizer_20261101/boot754.py results/regular_probe_completeness_20261101/entry.py',
 'commands':['results/regular_probe_completeness_20261101/prepare.py','results/regular_probe_completeness_20261101/runtime.py controls controls_resealed','results/regular_probe_completeness_20261101/runtime.py pilot','results/regular_probe_completeness_20261101/runtime.py main','results/regular_probe_completeness_20261101/deliver.py'],
 'bulk_ignored':True,'historical_outputs_modified':False}
(D/'MANIFEST.json').write_text(json.dumps(manifest,sort_keys=True,indent=2)+'\n')
cpu=usage()-start
ledger=json.loads((D/'RUNTIME.json').read_text())
prior=ledger.get('delivery_extraction_runs',[ledger['delivery_extraction_cpu']] if 'delivery_extraction_cpu' in ledger else [])
ledger['delivery_extraction_runs']=prior+[cpu]; ledger['delivery_extraction_cpu']=sum(ledger['delivery_extraction_runs'])
ledger['measured_total_including_delivery']=ledger['measured_cpu']+ledger['delivery_extraction_cpu']
ledger['charged_total']=ledger['measured_total_including_delivery']+ledger['preparation_delivery_charge']
(D/'RUNTIME.json').write_text(json.dumps(ledger,sort_keys=True,indent=2)+'\n')
print(chain.canonical({'delivery_cpu':cpu,'charged_total':ledger['charged_total'],'files':len(files),'bulk_bytes':manifest['total_bytes'],'reachable_relative_mergers_reversible':rev_joint_mergers,'no00':no00,'witnesses':len(witnesses)}))
