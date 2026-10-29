#!/usr/bin/env python3
"""Stages, time gates, immutable seals and complete seed regeneration."""
import datetime, hashlib, json, os, subprocess, sys, time
from pathlib import Path
from pipeline_history import O,G,ARMS,canon,digest,select,factory,export,validate,measure,summary,render,read_bundle,validate_bundle
START=datetime.datetime.fromisoformat('2026-10-29T22:11:31+00:00');CAP=10800;RESERVE=1200

def clock(label,reserve=0):
    now=datetime.datetime.now(datetime.timezone.utc);used=(now-START).total_seconds()
    with (O/'HISTORY_CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':label,'utc':now.isoformat(),'elapsed':used,'remaining':CAP-used})+'\n')
    if used+reserve>=CAP:raise RuntimeError('awake cap/reserve exhausted at '+label)
    return used

def filehash(p):
    b=Path(p).read_bytes();return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def seal(name,files,extra):
    value={'files':[filehash(p) for p in files],**extra};(O/name).write_text(json.dumps(value,indent=2,sort_keys=True)+'\n');return value

def gen(path,ids):
    with path.open('x') as f:
      for t in ids:
        clock('generate_'+str(t),RESERVE)
        p=factory(t);x=export(p)
        if len(p['pt'])!=9 or sum(map(len,p['pt']))!=1027:raise ValueError('wrong source framing')
        w={'source':p,'export':x};f.write(canon({'payload':w,'sha256':digest(w)})+'\n');f.flush()

def regenerate(path,ids,clean_path):
    with path.open() as f, clean_path.open('x') as out:
      for t,line in zip(ids,f):
        clock('regenerate_'+str(t),RESERVE)
        saved=json.loads(line);assert digest(saved['payload'])==saved['sha256'];p=factory(t);x=export(p)
        rebuilt={'source':p,'export':x}
        assert canon(saved['payload'])==canon(rebuilt),'regeneration '+str(t)
        out.write(canon({'payload':rebuilt,'sha256':digest(rebuilt)})+'\n')
    assert path.read_bytes()==clean_path.read_bytes()

def oracle():
    env=os.environ.copy();env.update(EDIT_NAMESPACE='336000000',NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle',UV_THREADPOOL_SIZE='1',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'))
    checks=[]
    for t in (336000300,336000301,336000302,336000303):
      p=factory(t);q=json.loads(subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/'oracle.cjs'),str(t)],check=True,capture_output=True,env=env,timeout=180).stdout)
      for k in ('pt','key','book','edits','rejected_plans','rejections','attempts'):assert p[k]==q[k],(t,k)
      checks.append({'trial':t,'plaintext_exact':True,'key_exact':True,'accepted_and_rejected_plans_exact':True,'rejection_counts':p['rejections']})
    (O/'SOURCE_AUDIT_HISTORY.json').write_text(json.dumps({'checks':checks},indent=2)+'\n')

def pilot():
    clock('pre_oracle',reserve=RESERVE);oracle();clock('pre_pilot',reserve=RESERVE)
    ids=select(336020000,8);p=G/'pilot.jsonl';start=time.monotonic();gen(p,ids);generated=time.monotonic()-start
    start=time.monotonic();ms=validate_bundle(p,ids);validated=time.monotonic()-start
    start=time.monotonic();regenerate(p,ids,G/'pilot_rebuilt.jsonl');regen=time.monotonic()-start
    # Timing includes full source/key generation, independent physical replay and reload.
    forecast=2*(64/8)*(generated+validated+regen)+120
    elapsed=clock('pilot_validation',reserve=RESERVE)
    result={'ids':ids,'groups':8,'en':4,'fi':4,'generation_s':generated,'validation_s':validated,'regeneration_s':regen,'twofold_forecast_s':forecast,'remaining_after_delivery_reserve_s':CAP-elapsed-RESERVE,'different_windows':sum(m['different_windows'] for m in ms),'source_and_key_arrays_shared':True,'physical_scatter_roundtrips_and_deck_paths':True,'partition_and_direct_counter_agree':True,'full_seed_regeneration_exact':True}
    (O/'PILOT_HISTORY.json').write_text(json.dumps(result,indent=2)+'\n')
    if forecast>CAP-elapsed-RESERVE:raise RuntimeError('pilot twofold forecast exceeds cap')
    print(json.dumps(result),flush=True)

def main():
    clock('pre_main',reserve=RESERVE);pilotdata=json.loads((O/'PILOT_HISTORY.json').read_text());assert pilotdata['twofold_forecast_s']<pilotdata['remaining_after_delivery_reserve_s']
    assert json.loads((O/'REHEARSAL_HISTORY.json').read_text())['serialized_export_validate_render']
    code=['HISTORY_PROTOCOL.md','INPUTS.json','factory.cjs','oracle.cjs','pipeline_history.py','rehearsal_history.py','run_history.py','REHEARSAL_HISTORY.json','SOURCE_AUDIT_HISTORY.json','PILOT_HISTORY.json']
    ids=select(336100000,128)[64:];assert not set(ids).intersection(json.loads((O/'MAIN_FREEZE.json').read_text())['ids']);seal('MAIN_FREEZE_HISTORY.json',[O/x for x in code]+[G/'toy_controls.json',G/'fixtures.jsonl',G/'self_controls.jsonl',G/'fixture_report.md'],{'ids':ids,'arms':list(ARMS),'selector':'next unused 32 per language after first 64 groups, by legacy residue, interleaved','budget':'3 hours since 22:11:31 UTC, 20 minutes delivery reserve','fixture_namespace':336000000,'edit_namespace':336000000,'pilot_namespace':336020000,'main_namespace':336100000})
    clock('main_frozen',reserve=RESERVE);path=G/'main.jsonl';gen(path,ids);clock('main_exported',reserve=RESERVE)
    ms=validate_bundle(path,ids);table=summary(ms);out=G/'table.json';out.write_text(json.dumps(table,sort_keys=True,indent=2,allow_nan=False)+'\n');report=G/'report.md';report.write_text(render(ms));
    # Seal all individual measurements and complete tables/report before headline comparisons.
    seal('MEASUREMENTS_SEAL_HISTORY.json',[path,out,report],{'groups':64,'physical_packets':128,'interpretation_started':False})
    clock('measurements_and_report_sealed',reserve=RESERVE)
    # Recreate source/key, complete traces and serialized rows for every group.
    clean=G/'clean';clean.mkdir();regenerate(path,ids,clean/'main.jsonl');clock('main_seed_regeneration',reserve=RESERVE)
    rows=validate_bundle(clean/'main.jsonl',ids)
    (clean/'table.json').write_text(json.dumps(summary(rows),sort_keys=True,indent=2,allow_nan=False)+'\n');(clean/'report.md').write_text(render(rows))
    assert (clean/'table.json').read_bytes()==out.read_bytes() and (clean/'report.md').read_bytes()==report.read_bytes()
    (O/'VALIDATION_HISTORY.json').write_text(json.dumps({'groups':64,'packets':128,'characters':128*1027,'all_source_key_trace_rows_seed_regenerated':True,'all_roundtrip_and_deck_paths_checked':True,'independent_direct_counts':True,'clean_table_and_report_bytes_equal':True,'different_windows':sum(m['different_windows'] for m in ms),'main_file':filehash(path)},indent=2)+'\n');clock('complete_validation',reserve=RESERVE)
    print(json.dumps({'status':'complete','groups':64,'different_windows':sum(m['different_windows'] for m in ms)}),flush=True)
if __name__=='__main__':
    clock('start_'+sys.argv[1],reserve=RESERVE)
    {'pilot':pilot,'main':main}[sys.argv[1]]()
