"""After-seal receipt audit and housekeeping only. No physical selector imports."""
import sys,os,json,hashlib,subprocess,runpy
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parent
REPO=ROOT.parents[1]
GEN=ROOT/'generated'
HIST=REPO/'results/shared_predecessor_stream_decoding_20261101'

def pack(x): return json.dumps(x,sort_keys=True,separators=(',',':'))
def save(name,x): (ROOT/name).write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def load(p): return json.loads(p.read_text())
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def audit():
    assert (ROOT/'MAIN_SEAL.json').exists()
    records=[json.loads(t) for t in (GEN/'mainA/physical.jsonl').read_text().splitlines()]
    # The twelfth preparation equivalent: historical DECLARATIONS ONLY expansion,
    # after all scientific seals. No engine/inverse/consumer imported.
    historical=runpy.run_path(str(HIST/'domain849.py'))['catalogue']()
    own=[{k:r[k] for k in ('id','kind','relation')}|{'bodies':[b['spec'] for b in r['bodies']]} for r in records]
    declarations=own==historical
    summaries={label:load(GEN/label/'summary.json') for label in ('coldA','coldB','minimum','shift','mainA','mainB')}
    sourceparts={}; physicalcounts={}; transformed_bad=[]; fixtures={}
    for label in ('coldA','minimum','shift'):
        rows=load(GEN/label/'report.json')['rows']; wrong_bin=wrong_lists=all_double=global_double=own_double=0
        for r in rows:
            for bi,b in enumerate(r['bodies']):
                s=b['spec']; p=s['p']; ownp=[p,p]
                for t,((v,x),c) in enumerate(zip(s['word'],b['out'])):
                    wrong_bin+=s['names'].index(c)%s['A'][v]!=x
                    doubled=c==p; all_double+=doubled
                    if s['feedback']=='global': global_double+=doubled
                    else: own_double+=doubled
                    if label=='shift':
                        prev=ownp[v] if s['feedback']=='own' else p
                        cell=[s['names'][k] for k in range(x,s['N'],s['A'][v])]
                        correct=cell[(cell.index(prev)+1)%len(cell)] if prev in cell else cell[0]
                        requested=(correct+1)%s['N'] if v==1 else correct
                        if c!=requested:
                            transformed_bad.append(dict(row=r['id'],body=bi,event=t,voice=v,
                              predecessor=prev,unmutated=correct,actual=c,requested=requested))
                    p=c; ownp[v]=c
                expected=[[a for v,a in s['word'] if v==i] for i in (0,1)]
                wrong_lists+=sum(a!=b for a,b in zip(expected,b['inverse']))
            if label=='coldA' and r['kind']=='fixture':
                fixtures[r['id']]=[b['out'] for b in r['bodies']]
        sourceparts[label]=dict(event_bin_errors=wrong_bin,inverse_list_errors=wrong_lists,
          combined=wrong_bin+wrong_lists,reported=summaries[label]['diagnostics']['source'])
        physicalcounts[label]=dict(all_doubles=all_double,global_doubles=global_double,own_intervention_doubles=own_double)
    historical_summaries={k:load(HIST/v)['result']['summary'] for k,v in
      (('coldA','PILOT_A.json'),('minimum','MINIMUM.json'),('shift','SHIFT.json'))}
    comparisons={}
    for label in historical_summaries:
        h=historical_summaries[label]; o=summaries[label]
        comparisons[label]=dict(base_bad=[o['base_bad'],h['bad_base']],
          bad_rows=[o['decision']['bad_rows'],h['bad_rows']],
          rule=[o['diagnostics']['rule'],h['rule']],
          global_double=[o['diagnostics']['doubles'],h['global_doubles']],
          event_source=[sourceparts[label]['event_bin_errors'],h['source']],
          empty=[o['census']['empty'],h['epsilon']])
    journal=[json.loads(l) for l in (ROOT/'CHILDREN.jsonl').read_text().splitlines()]
    meters={}
    for label in ('coldA','coldB','minimum','shift','mainA','mainB'):
        for k,v in summaries[label]['meter'].items(): meters[k]=meters.get(k,0)+v
    control=load(ROOT/'CONTROLS.json')
    for r in control['routes']:
        for k,v in r['summary']['meter'].items(): meters[k]=meters.get(k,0)+v
    plan=load(ROOT/'PLAN854.json'); pre=load(ROOT/'PRECHECK.json')['arithmetic']
    # Charge ALL fixed allowances, even when actual work is much less. This pays
    # unused declaration constructions in small() and both sides of comparisons.
    inclusive={k:6*pre['catalogue'][k]+pre['preparation'][k]+plan['control_provision'][k]+plan['delivery_provision'][k]
               for k in plan['ceilings']}
    inclusive['cpu']+=plan['controller_cpu']
    assert all(inclusive[k]<=plan['ceilings'][k] for k in inclusive)
    assert len(journal)==25 and all(r['collected'] for r in journal)
    assert sum(r['intentional_interruption'] for r in journal)==1
    assert all(r['cpu']<25 for r in journal)
    assert declarations and len(transformed_bad)==2
    result=dict(utc=datetime.now(timezone.utc).isoformat(),after_all_own_seals=True,
      verdict='USEFUL_PARTIAL_REQUIRED_MUTANT_SPECIFICATION_FAILURE_AFTER_MAIN',
      main='EXECUTED_NUMERICALLY_NOT_COMPLIANT',declarations_equal=declarations,
      rows_compared=len(own),bodies_compared=sum(len(r['bodies']) for r in own),
      failed_requested_mutant_events=transformed_bad,source_diagnostic_decomposition=sourceparts,
      physical_double_counts=physicalcounts,fixtures=fixtures,historical_comparison=comparisons,
      counts_classification=dict(source='own diagnostic adds inverse-list mismatches',
        doubles='295 versus293 is a REAL named mutant specification error',
        bytes='own six streams/full paths and replay schema; historical five streams not byte-equivalent'),
      science_meters=meters,inclusive_conservative_charge=inclusive,
      collected_children=len(journal),measured_supervised_child_cpu=sum(r['cpu'] for r in journal),
      unexpected_worker_failures=sum(bool(r['returncode']) and not r['intentional_interruption'] for r in journal),
      timeouts=sum(r['timeout'] for r in journal),spares_used=0,
      controls=dict(routes=18,lawful=6,faults=12,semantic_routes=16,parser_only_faults=2),
      paper_commit='6c796c10f567661ae3770279855fa6954a3f053b',
      freeze_commit='7b1de59b3935280c8e51d806d4bc3e3833494944',
      literal_only_domain_read_passed=False,compliant_main_credit=False,whole_task_credit=False,
      new_physics_after_failure=False)
    save('FINAL_AUDIT.json',result)
    # Preserve raw original Git commit objects independently of future rebases.
    objects={}
    for label,key in (('paper',result['paper_commit']),('freeze',result['freeze_commit'])):
        raw=subprocess.check_output(['git','cat-file','commit',key])
        objects[label]=dict(id=key,raw_commit=raw.decode(),sha256=hashlib.sha256(raw).hexdigest())
    save('ORIGINAL_GIT_OBJECTS.json',objects)
    print(pack({k:result[k] for k in ('verdict','declarations_equal','failed_requested_mutant_events',
      'source_diagnostic_decomposition','physical_double_counts','collected_children',
      'measured_supervised_child_cpu','inclusive_conservative_charge')}))

def manifest():
    files={str(p.relative_to(GEN)):dict(bytes=p.stat().st_size,sha256=sha(p))
           for p in sorted(GEN.rglob('*')) if p.is_file()}
    save('GENERATED_MANIFEST.json',dict(files=files,count=len(files),bytes=sum(v['bytes'] for v in files.values())))

def fold():
    # Only committed pending handoffs; do not inspect855/856 or any other clone.
    entries=[]; pieces=[]
    for rel in ('notes/pending/step852_IDEAS_ROWS.md','notes/pending/step853_IDEAS_ROWS.md'):
        p=REPO/rel
        if not p.exists(): continue
        raw=p.read_bytes(); gitraw=subprocess.check_output(['git','show','HEAD:'+rel])
        assert raw==gitraw
        blob=subprocess.check_output(['git','rev-parse','HEAD:'+rel],text=True).strip()
        commit=subprocess.check_output(['git','log','-1','--format=%H','--',rel],text=True).strip()
        entry=dict(path=rel,sha256=hashlib.sha256(raw).hexdigest(),blob=blob,commit=commit,
          source_text=raw.decode())
        entries.append(entry)
        normalized=raw.decode().replace('../TOTAL_STREAM_ENCODER_EQUIVALENCE_LIMIT_20261101.md','TOTAL_STREAM_ENCODER_EQUIVALENCE_LIMIT_20261101.md')
        pieces.append('\n## Step854 fold of committed '+p.stem+'\n\nOriginal source `'+rel+'`, SHA256 `'+entry['sha256']+'`, Git blob `'+blob+'`, last source commit `'+commit+'`. Original text and qualifications retained; only the853relative report link is rebased.\n\n'+normalized+'\n')
    ledger=REPO/'notes/IDEAS.md'
    with ledger.open('a') as f: f.write(''.join(pieces))
    for e in entries: (REPO/e['path']).unlink()
    save('FOLDED_HANDOFFS.json',dict(entries=entries,planner='COMPLETED852/NEXT_DUE857',
      qualification='852 stricter-paper diagnostic caps checked before main;853 finite-program unbounded-tape scope;851 partial after-main reserve/preparation failure'))

def delivery_seal():
    utc=datetime.now(timezone.utc).isoformat()
    with (ROOT/'CHECKPOINTS.jsonl').open('a') as f:
        f.write(pack(dict(stage='delivery-original-seal',utc=utc))+'\n')
    frozen=load(ROOT/'SOURCE_PINS.json')['sources']
    checked={name:sha(ROOT/name)==pin['sha256'] for name,pin in frozen.items()}
    assert all(checked.values()), 'frozen source changed; do not conceal'
    inputs={}
    for rel in ('results/prefix_acceptance_normalizer_20261101/boot754.py',
                'results/shared_predecessor_stream_decoding_20261101/domain849.py'):
        p=REPO/rel; original=subprocess.check_output(['git','show','7b1de59b3935280c8e51d806d4bc3e3833494944:'+rel])
        assert original==p.read_bytes()
        inputs[rel]=dict(bytes=len(original),sha256=hashlib.sha256(original).hexdigest(),
          original_freeze_blob=subprocess.check_output(['git','rev-parse','7b1de59b3935280c8e51d806d4bc3e3833494944:'+rel],text=True).strip())
    paths=[p for p in sorted(ROOT.iterdir()) if p.is_file() and p.name not in
           ('DELIVERY_SEAL.json','DELIVERY_LINEAGE.json','ORIGINAL_DELIVERY_OBJECT.json')]
    paths += [REPO/rel for rel in ('README.md','notes/IDEAS.md','data/research-map.json',
      'research-map.html','notes/SHARED_PREDECESSOR_STREAM_REDTEAM_20261101.md')]
    files={str(p.relative_to(REPO)):dict(bytes=p.stat().st_size,sha256=sha(p)) for p in paths}
    digest=hashlib.sha256(pack(files).encode()).hexdigest()
    save('DELIVERY_SEAL.json',dict(utc=utc,delivery_digest_sha256=digest,files=files,
      frozen_source_unchanged=checked,original_input_blobs=inputs,
      paper_commit='6c796c10f567661ae3770279855fa6954a3f053b',
      freeze_commit='7b1de59b3935280c8e51d806d4bc3e3833494944',
      verdict='USEFUL_PARTIAL_REQUIRED_MUTANT_SPECIFICATION_FAILURE_AFTER_MAIN',
      failed_gates=['literal-only domain read','required physical-label shift mutant',
        'compliant semantic pilot authorization before main'],
      resource_component_gates='PASS; no post-outcome expansion',
      science_rerun_after_failure=False,planner='COMPLETED852/NEXT_DUE857'))
    print(pack(dict(utc=utc,delivery_digest_sha256=digest,files=len(files))))

if __name__=='__main__': {'audit':audit,'manifest':manifest,'fold':fold,'seal':delivery_seal}[sys.argv[1]]()
