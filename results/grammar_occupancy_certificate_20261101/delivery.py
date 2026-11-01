print('OCCUPANCY_DELIVERY_ENTRY',flush=True)
import os,sys,signal,faulthandler
faulthandler.enable(); signal.alarm(0)
from pathlib import Path
R=Path(__file__).resolve().parent; REPO=R.parents[1]
os.environ.update(TMPDIR=str(R/'generated/tmp'),XDG_CACHE_HOME=str(R/'generated/cache'))
import json,hashlib,subprocess,collections

def load(p): return json.loads(p.read_text())
def dump(p,x): p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
# Administrative extraction from ALREADY SEALED streams; no encoder/solver imports.
rows=[json.loads(x) for x in (R/'generated/main_a/OBJECT.jsonl').read_text().splitlines()]
audits=[json.loads(x) for x in (R/'generated/main_a/AUDIT.jsonl').read_text().splitlines()]
by={r['spec']['id']:r for r in rows}; selected=['T/3/CY/40/0/0/1','T/3/CY/1/0/0/1','T/3/CY/0/0/0/0','T/3/CY/2/0/0/0','T/3/CY/1/1/1/1']
selected+=sorted(r['spec']['id'] for r in rows if r['spec']['scope']=='tiny' and r['bound']==7)[:1]
selected+=sorted(r['spec']['id'] for r in rows if r['spec']['scope']=='native')
dump(R/'SELECTED_WITNESSES.json',dict(selection='Post-main illustrations only; whole domain retained in sealed ignored streams. No new test or selection credit.',rows=[{k:v for k,v in by[i].items() if k!='edges'} for i in selected]))
(R/'CONTROLS.json').write_bytes((R/'generated/controls/CONTROLS.json').read_bytes())
freeze=load(R/'FREEZE.json'); checks={p:hashlib.sha256((R/p).read_bytes()).hexdigest()==pin['sha256'] for p,pin in freeze['pins'].items()}
dump(R/'FROZEN_SOURCE_CHECK.json',dict(original_commit=freeze['original_commit'],all_unchanged=all(checks.values()),checks=checks))
# Charge independent expected physical graph edges as transitions too, from recipes
# appearing in already parsed records. This extraction does NOT re-encode sources.
expected_edges=0; audited=0
for name in ('controls','pilot_a','pilot_shift','pilot_drop0','main_a','main_b'):
    paths=sorted((R/'generated'/name).glob('*/OBJECT.jsonl')) if name=='controls' else [R/'generated'/name/'OBJECT.jsonl']
    for p in paths:
        for line in p.read_text().splitlines():
            s=json.loads(line)['spec']; audited+=1
            if s['scope']=='tiny': present=sum((s['gi']//(3**i))%3!=0 for i in range(4))
            elif s['gi']=='U': present=s['a']
            elif s['gi']=='ALT': present=2
            else: present=2*s['a']-1
            expected_edges+=s['n']*present
runtime=load(R/'RUNTIME_SUMMARY.json')
dump(R/'OPERATION_ACCOUNTING.json',dict(constructor_query_rows=runtime['meter']['query_rows'],physical_object_report_occurrences=runtime['meter']['query_rows']+runtime['meter']['report_rows'],parsed_and_independently_audited_rows=audited,constructed_transitions=runtime['meter']['transitions'],consumer_expected_transitions=expected_edges,inclusive_physical_transition_equations=expected_edges+runtime['meter']['transitions'],instrumented_graph_visits=runtime['meter']['graph_ops'],prefix_layers=runtime['meter']['prefix_layers'],emitted_checked_labels=runtime['meter']['labels'],explicit_path_symbols=runtime['meter']['path_symbols'],pair_ops=0,graph_visit_unit='Instrumented adjacency/fixed-point/prefix-layer visits; label equations and path simulations separately charged. Not Python instructions.'))
# Fold exactly the committed ready837 handoff, preserving its historical cadence
# recommendation verbatim; current owner direction accepts completed837/next842.
pending=REPO/'notes/pending/step837_IDEAS_ROWS.md'
ledger=REPO/'notes/IDEAS.md'; text=ledger.read_text()
if pending.exists():
    raw=pending.read_bytes(); committed=subprocess.check_output(['git','show','HEAD:notes/pending/step837_IDEAS_ROWS.md'],cwd=REPO)
    if raw!=committed: raise RuntimeError('PENDING_NOT_COMMITTED_READY')
    handoff=raw.decode(); digest=hashlib.sha256(raw).hexdigest()
    if 'REPLICATION_COMPLETE' not in handoff: raise RuntimeError('HANDOFF_NOT_READY')
    block=f'\n<!-- step839 ready837 administrative fold sha256:{digest} -->\n'+handoff+'\nOwner/planner disposition in step839: accept independently completed837 as cadence evidence, completed837 / nextdue842. The handoff\'s earlier834/839 recommendation remains historical above.835 stays qualified partial and838 stays failed-required-pilot, neither renewed by title. No837 scientific replay or840/841 running-output access.\n\n'
    marker='<!-- causal-response-support-entropy step836 -->'
    text=text.replace(marker,block+marker,1); pending.unlink()
    dump(R/'READY_HANDOFF.json',dict(path='notes/pending/step837_IDEAS_ROWS.md',sha256=digest,committed=True,folded=True,owner_planner_cadence='completed837 / nextdue842',already_folded838='41faf05b; not recreated'))
ledger.write_text(text)
