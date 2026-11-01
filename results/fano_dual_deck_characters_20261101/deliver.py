"""Administrative preservation/manifest only; no new physical calculations."""
import json
import subprocess
import time
from runtime import ROOT,START,FIELDS,entry,clock,write,digest,totals

GIT=['git','-c','pack.threads=1','-c','gc.auto=0','-c','maintenance.auto=false']
def git(*args):return subprocess.check_output(GIT+list(args),cwd=ROOT.parents[1],stdin=subprocess.DEVNULL)

if __name__=='__main__':
    entry();clock('delivery:before:preservation')
    freeze_commit='103f5b78'
    frozen=json.loads((ROOT/'FREEZE.json').read_bytes());full=git('rev-parse',freeze_commit).decode().strip()
    lineage=ROOT/'generated/lineage';lineage.mkdir(exist_ok=True)
    ref='refs/eyeloop/step861/freeze'
    subprocess.run(GIT+['update-ref',ref,full],cwd=ROOT.parents[1],check=True,stdin=subprocess.DEVNULL)
    bundle=lineage/'freeze.bundle'
    if not bundle.exists():subprocess.run(GIT+['bundle','create',str(bundle),ref,'^'+frozen['head_before']],cwd=ROOT.parents[1],check=True,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    raw=git('cat-file','commit',full);(lineage/'freeze.commit').write_bytes(raw)
    source_blobs=[]
    for name in frozen['sources']:
        path='results/fano_dual_deck_characters_20261101/'+name
        blob=git('rev-parse',full+':'+path).decode().strip();data=git('cat-file','blob',blob)
        (lineage/(blob+'.blob')).write_bytes(data)
        source_blobs.append({'path':path,'blob':blob,**digest(data)})
    report=json.loads((ROOT/'generated/main_a/report.json').read_bytes())
    write(ROOT/'CERTIFICATE.json',report['certificate'])
    write(ROOT/'COVERAGE_CERTIFICATES.json',{'fixed_words':['0^7','1^76'],
        'rows':[{'A':r['A'],'rep':r['rep'],'name':r['name'],'word_length':len(r['w']),
                  'positions':r['positions'],'labels':r['out']} for r in report['physical'][672:] if len(r['w']) in (7,76)],
        'joint_coverage':[{'A':x['A'],'rep':x['rep'],'name':x['name'],'count':len(x['sites'])} for x in report['decision']['coverage']]})
    children=[json.loads(s) for s in (ROOT/'CHILDREN.jsonl').read_text().splitlines()]
    assert len(children)==15 and all(c['collected'] for c in children)
    fee=totals(6);measured=sum(c['child_cpu'] for c in children)
    # No refund: full conservative scientific fees remain charged, and measured
    # childCPU is additionally included even though this deliberately double pays.
    conservative_cpu=fee[-1]+measured
    results={'status':'USEFUL_PARTIAL_REQUIRED_CONTROL_FAILURE_AFTER_NUMERICAL_MAINS',
       'mathematical_result':'entire source-word characters equal, actual menus not simultaneously conjugate',
       'full_catalogues':6,'physical_rows':4368,'source_events':4272,'epsilon_rows':48,
       'matrix_domain':168,'exhaustive_intertwiners_per_certificate':5040,
       'character_equality':'EVERY source word by rank proof, not bounded-word inference',
       'C_full_catalogues':6,'C_main_visits':report and json.loads((ROOT/'MAIN_A.json').read_bytes())['C']['visits'],
       'lawful_main':report['decision'],'mutants':json.loads((ROOT/'CONTROLS.json').read_bytes())['full_mutants'],
       'main_stream_comparison':json.loads((ROOT/'COMPARE_MAIN_A_MAIN_B.json').read_bytes()),
       'actual_charged_full_fees_plus_fixed':dict(zip(FIELDS,fee)),
       'conservative_inclusive_cpu_seconds':conservative_cpu,'measured_supervised_child_cpu_seconds':measured,
       'supervised_children_collected':15,'supervised_children_launched':15,
       'retained_failed_administrative_attempts':1,'scientific_retries':0,'unused_equivalents':8,
       'compliant_main':False,'independent_completed_screen':False,'cadence_credit':False,
       'readable_eye_text':False,'eye_access':False,'gate_credit':False,
       'runtime_definition':'680 full scientific+fixed fees PLUS every measured supervised childCPU;500 fixed seconds still covers direct commands, supervisors, preparation, source rereads, artifact/Git/rebase/push and final tail',
       'utc':clock('delivery:checkpoint:preservation')}
    write(ROOT/'RESULTS.json',results)
    generated=[]
    for p in sorted((ROOT/'generated').rglob('*')):
        if p.is_file():generated.append({'path':str(p.relative_to(ROOT)),**digest(p.read_bytes())})
    write(ROOT/'GENERATED_MANIFEST.json',{'files':generated,'file_count':len(generated),
        'bytes':sum(x['bytes'] for x in generated),'regeneration':'REPRODUCE.md; original frozen numerical commands, not authorization to repair/retry'})
    write(ROOT/'DELIVERY.json',{'start_utc':START,'freeze_utc':frozen['freeze_utc'],'freeze_commit':full,
        'head_before_freeze':frozen['head_before'],'raw_freeze_commit':raw.decode(),'source_blobs':source_blobs,
        'local_preservation_ref':ref,'bundle':digest(bundle.read_bytes()),
        'bundle_prerequisite':frozen['head_before'],'delivery_base_head':git('rev-parse','HEAD').decode().strip(),
        'source_blobs_preserved':True,'freeze_rebased':False,'lineage_updates':'append after ordinary push rejection; never change frozen sources',
        'status':results['status'],'inclusive_cpu_seconds':conservative_cpu,
        'children':'15/15 supervised children collected; all direct invocations awaited',
        'utc':results['utc']})
    print(json.dumps({'status':results['status'],'children':'15/15','measured_child_cpu':measured,
                      'conservative_inclusive_cpu':conservative_cpu,'generated_bytes':sum(x['bytes'] for x in generated)}))
