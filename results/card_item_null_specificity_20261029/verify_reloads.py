from pipeline import *
clock('pilot clean replay before')
for stage,base,n in [('pilot',324012000,16)]:
 src=G/(stage+'_jobs.json');dst=G/(stage+'_replay_packets.jsonl');env=os.environ.copy();env.update(NOITA_DATA_ROOT=str(ROOT),PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(G),XDG_CACHE_HOME=str(G),EDIT_NAMESPACE='271000000')
 with (G/(stage+'_replay.log')).open('w') as log:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'worker.cjs'),str(src),str(dst),str(time.time()+3600)],cwd=ROOT,env=env,stdout=log,stderr=log,check=True,timeout=3600)
 assert dst.read_bytes()==(G/(stage+'_packets.jsonl')).read_bytes();s,check=finalized(records(dst),balanced(base,n));assert clean(s)==json.loads((G/(stage+'_scores.json')).read_text());assert clean(infer(s,balanced(base,n)))==json.loads((D/(stage.upper()+'_ROWS.json')).read_text());save(D/'PILOT_REPLAY.json',{'status':'PASS','packet':pin(dst),'checks':check,'scores_and_report_identity':True})
# Reconstruct the sealed main scores from the replay packet stream and verify
# persisted scores, production report, and their sealed hashes.
s,check=finalized(records(G/'main_replay_packets.jsonl'),balanced(324100000,128));assert clean(s)==json.loads((G/'main_scores.json').read_text());r=infer(s,balanced(324100000,128),200);assert clean(r)==json.loads((D/'MAIN_ROWS.json').read_text())
for x in json.loads((D/'MAIN_SEAL.json').read_text()).values():
 if isinstance(x,dict) and 'path' in x: assert pin(ROOT/x['path'])==x
assert pin(D/'MAIN_ROWS.json')==json.loads((D/'MAIN_REPORT_SEAL.json').read_text())['rows']
save(D/'RELOAD_AUDIT.json',{'status':'PASS','main':check,'sealed_scores_report_and_hash_identity':True});clock('pilot and reload audit checkpoint')
