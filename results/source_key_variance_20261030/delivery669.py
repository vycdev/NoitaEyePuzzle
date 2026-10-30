"""Compact receipts and deterministic stop-status rendering; no new research."""
from run669 import *


def render(s):
    assert s['status']=='STOPPED_ILLEGAL_CROSSING'
    assert s['main']['originals']==0 and all(v is None for v in s['main']['metrics'].values())
    out=['|Stage|Status|Evidence|','|---|---|---|',
         '|Authentication and frozen legality gate|COMPLETE|47 implementation files; nine pinned books|',
         '|Excluded legality probes|COMPLETE|Nine sources, four independent key cores, two arms; 72 admission cells|',
         '|Crossing|ILLEGAL|English key dimension27; Finnish key dimension30; disjoint unchanged-law supports|',
         '|Full instrument and controls|NOT RUN|Stage1 explicit stop rule|',
         '|Full-path pilot and runtime forecast|NOT RUN|Stage1 explicit stop rule|',
         '|Main256 pairs /512 originals|NOT RUN|No legal common key domain|',
         '|Main J5/C5/S2/E8 and variance fractions|UNMEASURED|No zeros, imputations, intervals or fractions supplied|',
         '|Main missingness/undefined E8|UNMEASURED|No main cells generated|',
         '|Independent legality and physical validation|PASS|72 admissions;36 packets;36,972 characters each direction|',
         '|Complete excluded seed replay|PASS|Nine sources, four cores/eight arm keys,72 cells,36 packets byte-identical|']
    return '\n'.join(out)+'\n'


def main():
    clock('delivery_receipts_before',delivery=True)
    f=G/'factory'
    load=lambda name:json.loads((f/name).read_text())
    sources,keys,cells=[load(n) for n in ('sources.json','keys.json','admission.json')]
    save(D/'ADMISSION.json',cells)
    save(D/'SOURCES.json',[dict(row=s['q']['row'],seed=s['q']['seed'],book=s['source']['book'],
         alphabet=s['alphabet'],A=s['A'],source_hash=s['source_hash'],
         source_metadata_hash=s['source_metadata_hash'],used=s['used'],
         structural_attempts=s['source']['structural_attempts'],
         rejections=s['source']['rejections'],rejected_plans_sha256=js_sha(s['source']['rejected_plans']))
         for s in sources])
    save(D/'KEYS.json',[dict(column=k['q']['column'],seed=k['q']['seed'],A=k['q']['A'],
         core_hash=k['core_hash'],common_deck_hash=k['common_deck_hash'],
         scientific_arm_hashes=k['hashes'],
         complete_key_metadata_hashes={a:js_sha(v) for a,v in k['arms'].items()},
         base_attempts=k['base']['attempts'],core_attempts=k['core']['core_attempts']) for k in keys])
    auth=json.loads((D/'AUTHENTICATION.json').read_text())
    allowed={str((D/r['owned']).resolve()) for r in auth['implementation']}
    allowed.add(str((f/'probe669.cjs').resolve()))
    modules=load('probe_summary.json')['library_modules']
    assert all(p in allowed for p in modules)
    save(D/'DEPENDENCY_CLOSURE.json',dict(status='PASS',runtime_modules=[pin(pathlib.Path(p)) for p in modules],
         authenticated_superset_files=47,public_books=9,scientific_adapters='FACTORY_ADAPTER.patch',
         factory_shared=True,discovery_module_imported=True,discovery_called=False,
         own_independent_physical_route='validate669.py:physical',
         own_scientific_counters='NOT_IMPLEMENTED_STAGE1_STOP'))
    summary=dict(status='STOPPED_ILLEGAL_CROSSING',reason='No key has both read/actions cardinality27 and30 under unchanged632/644 laws',
        planned=dict(sources=8,keys=32,paired_cells=256,originals=512),
        diagnostic=dict(sources=9,books=9,key_cores=4,arm_keys=8,admission_cells=72,
                        legal=36,out_of_domain=24,off_law_key_dimension=12,
                        source_reuse='Every source object/hash fixed across four excluded key probes',
                        key_reuse='Every scientific arm-key object/hash fixed across nine excluded admission probes; encoded only same-domain rows',
                        legal_EN_key_reuse_sources=3,legal_FI_key_reuse_sources=6,
                        per_arm_common_core_deck=True),
        main=dict(sources=0,keys=0,paired_cells=0,originals=0,
                  metrics=dict(J5=None,C5=None,S2=None,E8=None),
                  decompositions=None,paired_contrast=None,uncertainty=None,
                  missingness=None,undefined_E8=None,
                  missing_reason='Main not generated; no observed or undefined values'),
        stages_2_to_5='NOT_RUN_REQUIRED_STAGE1_STOP',
        weights={},gate_credit=0,unknown_readable_text=False,
        main_no_replacement=True,source_or_output_selection=False,
        next='Within-language4-source by32-key crossings with independently drawn EN27 and FI30 key banks; no pooled common-key component')
    save(D/'SUMMARY.json',summary)
    (D/'STATUS.md').write_text(render(summary))
    replay=json.loads((D/'SUMMARY.json').read_text())
    assert render(replay)==(D/'STATUS.md').read_text()
    save(D/'ENVIRONMENT.json',dict(python=sys.version,python_executable=sys.executable,
         node=subprocess.check_output(['node','--version'],text=True).strip(),
         inherited_nice=os.getpriority(os.PRIO_PROCESS,0),
         further_nice_increment='Sandbox rejected extra+10; inherited nice10 already meets below-normal requirement',
         worker_limit=1,numerical_threads=1,clock='Conservative UTC elapsed charged as awake time; owner says Mac never sleeps',
         package_installs=0,numerical_libraries_used=False,helper_processes_left=0))
    save(D/'GENERATED_MANIFEST.json',dict(regeneration='REPRODUCE.md',
         files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()]))
    save(D/'RESEARCH_SEAL.json',dict(status='STOPPED_ILLEGAL_CROSSING',
         utc=dt.datetime.now(dt.timezone.utc).isoformat(),
         files=[pin(D/n) for n in ('SUMMARY.json','STATUS.md','ADMISSION.json','SOURCES.json',
                  'KEYS.json','VALIDATION.json','SEED_REPLAY.json','DEPENDENCY_CLOSURE.json')],
         scientific_frozen_files_unchanged=all(pin(ROOT/r['path'])==r for r in
             json.loads((D/'FREEZE.json').read_text())['files'])))
    clock('delivery_receipts_checkpoint',delivery=True)


def js_sha(x):
    return sha(json.dumps(x,separators=(',',':'),ensure_ascii=False).encode())


if __name__=='__main__':
    main()
