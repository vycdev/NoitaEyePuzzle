print('ENTRY802 closeout',flush=True)
import faulthandler
faulthandler.enable()
import ast,collections,datetime,hashlib,json,os,re,sys,time
from pathlib import Path
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
import audit802 as A
print('READY802 closeout',flush=True)

def locator(relative,symbol):
    path=A.ROOT/relative;src=path.read_text();tree=ast.parse(src);parts=symbol.split('.')
    node=next(x for x in tree.body if isinstance(x,(ast.FunctionDef,ast.ClassDef)) and x.name==parts[0])
    if len(parts)==2:node=next(x for x in node.body if isinstance(x,ast.FunctionDef) and x.name==parts[1])
    return dict(path=relative,symbol=symbol,line=node.lineno,end_line=node.end_lineno,sha256=A.sha(path))

def coverage():
    own='results/delayed_tableau_source_proof_20261101/';hist='results/delayed_rung_reissue_20261101/'
    refs={
      'M1':[(hist+'cnf_model795.py','Encoding.__init__'),(own+'independent802.py','legal_key')],
      'M2':[(hist+'laws795.py','banks'),(hist+'cnf_model795.py','Encoding.__init__'),(own+'components802.py','bank_tables')],
      'M3':[(hist+'cnf_model795.py','Encoding.__init__'),(own+'independent802.py','legal_key')],
      'M4':[(own+'independent802.py','gather'),(own+'rebuild802.py','queue_rows'),(own+'components802.py','queue_cnf_tables')],
      'M5':[(hist+'cnf_model795.py','Encoding.__init__'),(hist+'laws795.py','encode')],
      'M6':[(own+'independent802.py','push'),(hist+'laws795.py','positions')],
      'S1':[(hist+'source_model795.py','source'),(own+'independent802.py','symbolic_source')],
      'S2':[(own+'independent802.py','symbolic_source'),(own+'independent802.py','source_member')],
      'S3':[(hist+'encoder_template795.py','Encoding.source'),(own+'rebuild802.py','literal_support')],
      'S4':[(hist+'encoder_template795.py','Encoding.source'),(own+'components802.py','motif_tables')],
      'S5':[(hist+'encoder_template795.py','Encoding.source'),(own+'independent802.py','source_member')],
      'S6':[(hist+'source_probability.py','probability'),(own+'components802.py','source_mutants')],
      'L1':[(hist+'direct795.py','Expr'),(hist+'direct795.py','Model')],
      'L2':[(hist+'sat_template795.py','CNF.sync'),(hist+'sat_template795.py','CNF.expr')],
      'L3':[(hist+'sat_template795.py','CNF.add'),(hist+'sat_template795.py','CNF.boolean')],
      'L4':[(hist+'sat_template795.py','CNF.relation')],
      'L5':[(hist+'sat_template795.py','CNF.table')],
      'L6':[(hist+'sat_template795.py','CNF.sync'),(hist+'sat_template795.py','CNF.equal')],
      'L7':[(hist+'sat_template795.py','CNF.sync')],
      'L8':[(hist+'direct795.py','Constraint'),(hist+'direct795.py','Lit'),(hist+'sat_template795.py','CNF.sync')],
      'L9':[(own+'audit802.py','full'),(own+'rebuild802.py','physical')],
    }
    proof=(D/'PROOF.md').read_text();assert set(refs)==set(re.findall(r'^([MSL][0-9]+) ',proof,re.M))
    result=[]
    for identity,items in refs.items():
        line=next(i for i,s in enumerate(proof.splitlines(),1) if s.startswith(identity+' '))
        result.append(dict(obligation=identity,proof='PROOF.md',proof_line=line,locators=[locator(p,s) for p,s in items],discharged='algebraic argument; finite checks corroborate'))
    A.save('PROOF_LOCATOR_COVERAGE.json',dict(obligations=len(result),mechanics=6,source=6,lowering=9,entries=result,locator_check='syntactic locator coverage, not an automated mathematical proof',domain_correction='PROOF_DISCHARGE.md'))
    return result

def closeout():
    A.clock('before-independent-closeout');A.verify_frozen();A.pins()
    input_rows=json.loads((A.ROOT/'results/delayed_rung_reissue_20261101/INPUT_PINS.json').read_text())
    relocation=json.loads((A.ROOT/'results/delayed_rung_reissue_20261101/RELOCATION.json').read_text());pin_coverage=[]
    for row in input_rows:
        original=A.ROOT/row['path'];replacement=next((r for r in relocation if r['source']==row['path']),None)
        if original.exists():
            assert A.sha(original)==row['sha256'] and original.stat().st_size==row['bytes'];observed='original bytes verified'
        elif replacement:
            copy=A.ROOT/'results/delayed_rung_reissue_20261101'/replacement['destination'];assert A.sha(copy)==replacement['copy_sha256'];observed='manifest-named scientific relocation verified'
        else:observed='unused original dependency unavailable; not executed'
        pin_coverage.append(dict(**row,observation=observed))
    A.save('INPUT_PIN_COVERAGE.json',pin_coverage)
    full=json.loads((D/'FULL.json').read_text());rebuild=json.loads((D/'REBUILD.json').read_text());assert full==rebuild
    empty=json.loads((D/'EMPTY_REBUILD.json').read_text());assert empty['status']=='PASS'
    for rel,digest in empty['files'].items():assert A.sha(D/'generated/full'/rel)==A.sha(D/'generated/rebuild'/rel)==digest
    from local_recheck802 import certify_tables
    second_tables={name:certify_tables(json.loads((D/'generated'/name/'tables.json').read_text())) for name in ('full','rebuild')}
    A.save('INDEPENDENT_LOCAL_RECHECK.json',dict(status='PASS',tables=second_tables,checker_sha256=A.sha(D/'local_recheck802.py'),scope='separate full-domain coverage and semantic evaluation; no finite-to-large-N inference'))
    from validator802 import validate_report
    reports={name:validate_report(D/'generated'/name/'report') for name in ('full','rebuild')}
    cov=coverage();assert len(cov)==21
    fx=json.loads((D/'generated/full/report/fixtures.json').read_text());kinds=collections.Counter()
    for row in fx:kinds.update(row['constraint_kinds'])
    assert set(kinds)=={'linear','element','all_diff','table','exactly_one','bool_and','bool_or'}
    rows=[json.loads(x) for x in (D/'COLLECTION.jsonl').read_text().splitlines()]
    assert all(x['collected'] for x in rows)
    runtime=json.loads((D/'RUNTIME_CONTROLS.json').read_text());assert runtime['status']=='PASS'
    # All historical pins and all sealed own scientific bytes are checked again after rebuilding.
    A.verify_frozen();A.pins()
    state=dict(controls=True,order=False,inputs=True,complete=True,sensitive=True,timely=True,fault=False,proved=True)
    label=A.finalize(state);assert label=='CONTROL_ORDER_MISSED'
    A.save('FINAL_LABEL.json',dict(label=label,mechanics='ALGEBRAIC_EQUIVALENCE within compiler domain N4..999,A2..floor(N/2),k2,d>=0',source='ALGEBRAIC_EQUIVALENCE within original valid small-N nine-body source domain',lowering='ALGEBRAIC_EQUIVALENCE for all used primitives and domains<1000',proof_obligations=21,scientific_mismatches=0,historical_faults=0,remaining_obligations=['A clean independent audit remains unmet: pre-seal compact_class exposure cannot be cured.','No unchanged historical source compiler exists here for N83; no source equivalence is claimed there.','Python, the SAT library and reviewed mathematical reasoning remain trusted boundaries, without a proof-assistant or checked UNSAT certificate.'],replaces_799_cadence=False,preserves_799=True,preserves_795=True,no_readable_eye_text=True,recovery_credit=0,family_points=0,eye_key_bits=0,actual_message_run=False,summary=full))
    outer=[r for r in rows if not r['name'].startswith('nested-child')]
    A.save('VALIDATION.json',dict(status='PASS',reports=reports,constraint_kind_counts=dict(kinds),all_expected_counts=True,pins_preserved=True,frozen_hashes_preserved=True,independent_rebuild=True,own_children_collected_before_closeout=len(rows),outer_launched_child_inclusive_cpu_seconds=sum(r['inclusive_cpu_seconds'] for r in outer),cpu_scope='Nested lifecycle child is included only through its waited parent; raw per-handle rows remain preserved. Outer launch-controller overhead is charged in awake wall time.',required_late_new_pipeline_controls=0,independence_order_missed=1))
    A.clock('after-independent-closeout')

def manifest():
    files=[]
    for path in sorted((D/'generated').rglob('*')):
        if path.is_file() and not path.name.startswith('delivery-'):files.append(dict(path=str(path.relative_to(D)),bytes=path.stat().st_size,sha256=A.sha(path)))
    A.save('GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(x['bytes'] for x in files),regeneration='See REPRODUCE.md. All generated writes belong to this task; no historical generated storage was opened.',excluded_metadata='delivery-* files are mutable metadata-only Git-helper collection receipts, not scientific bulk; their child exits are checked on every invocation.'))

if __name__=='__main__':
    if sys.argv[1]=='closeout':closeout()
    elif sys.argv[1]=='manifest':manifest()
    else:raise ValueError(sys.argv[1])
