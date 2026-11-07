"""Read-only own-process checks and foreground bounded children for ROTDEC."""
from ra1156_common import *
import ctypes
def processes():
 proc=ctypes.CDLL('/usr/lib/libproc.dylib',use_errno=True);libc=ctypes.CDLL(None,use_errno=True)
 buf=(ctypes.c_int*32768)();n=proc.proc_listpids(4,os.getuid(),buf,ctypes.sizeof(buf));assert n>0
 rows=[];unavailable=[]
 for pid in [p for p in buf[:n//4] if p]:
  path=ctypes.create_string_buffer(4096);proc.proc_pidpath(pid,path,len(path))
  if not any(x in path.value.lower() for x in [b'python',b'ra1156',b'fd3']):continue
  mib=(ctypes.c_int*3)(1,49,pid);data=ctypes.create_string_buffer(65536);size=ctypes.c_size_t(len(data))
  if libc.sysctl(mib,3,data,ctypes.byref(size),None,0):unavailable.append(pid);continue
  argc=int.from_bytes(data.raw[:4],'little');args=[x.decode(errors='replace') for x in data.raw[4:size.value].split(b'\0') if x][:argc+1]
  if any('ra1156' in x or 'NoitaEyePuzzle-lane3' in x for x in args):rows.append(dict(pid=pid,args=args))
 return dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),method='Read-only libproc UID inventory plus KERN_PROCARGS2; ps denied',own_jobs=rows,unavailable_candidates=unavailable)
def before(stage):
 row=processes();assert not row['unavailable_candidates'],row
 assert all(r['pid']==os.getpid() for r in row['own_jobs']),('OWN_WORKER_OVERLAP',row)
 row.update(stage=stage,active_numerical_children_before_launch=0,numerical_worker_limit=1)
 with (R/'PROCESS1156.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
 return clock(stage)
def bounded(script,args=(),seconds=60):
 before('before_child_'+script);start=time.monotonic()
 child=subprocess.Popen([sys.executable,str(ROOT/'scripts'/script),*map(str,args)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
 try:
  out,err=child.communicate(timeout=seconds);status='DONE' if child.returncode==0 else 'ERROR'
 except subprocess.TimeoutExpired:
  child.kill();out,err=child.communicate(timeout=5);status='CAPPED'
 assert child.poll() is not None
 row=dict(script=script,args=list(args),pid=child.pid,status=status,returncode=child.returncode,seconds=time.monotonic()-start,reaped=True,stdout=out[-2500:],stderr=err[-4000:])
 with (R/'CALLS1156.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
 print(json.dumps({k:v for k,v in row.items() if k not in ['stdout','stderr']}),flush=True)
 if status=='ERROR':print(err,flush=True)
 return row
def stage0():
 before('stage0_pins')
 base=ROOT/'results/famdiv3b_1153_20261106'
 paths=[base/(x+'1153.json') for x in ['ROTOR83_CLASSDEF','ROTOR_DRAFT','ROTOR_COUNTGATE','ROTOR_VALIDATION_AMENDMENT','ROTOR_S3_CERTIFICATE']]
 paths += [ROOT/'scripts'/x for x in ['rd1155_solver.py','rd1155_controls.py','rd1155_sources.py','rd1155_nulls.py','rd1155_readability.py','fd3b_1153_nulls.py','fd3b_1153_readability.py','n1x995_source.py']]
 paths += [ROOT/'results/chainkey_1144_20261106/OPENINGTREE1144.json']
 write(R/'PINS1156.json',dict(start_utc=START.isoformat(),hard_awake_seconds=10800,pins=[pin(p) for p in paths],packet_sha256_only=PACKET_SHA,no_Eye_import=True,owner_gate='At least3/4 >=98% correct with every residual certified legal ciphertext-equivalent; complete reencryption and unreadable nulls.',numerical_workers=1,ladder_cap=300,R2plant0_cap=600,stage4_cap=1500))
 meta=[ROOT/'results'/d/('RESERVATIONS'+str(s)+'.json') for d,s in [('srcdec_1151_20261106',1151),('famdiv3b_1153_20261106',1153),('tcdec_1154_20261106',1154),('rotdec_1155_20261107',1155)]]
 prior=set()
 for p in meta:
  x=read(p)
  for k in ['prior_used_or_reserved_ids','prior_used_ids','reserved_ids','used_ids']:prior.update(x.get(k,[]))
  for k in ['sources','books']:prior.update(b['book'] for b in x.get(k,[]))
 ids=[i for i in range(74663,78000) if i not in prior][:80]
 write(R/'RESERVATIONS1156.json',dict(status='RESERVED_BEFORE_FETCH_OR_PLANTS',metadata=[pin(p) for p in meta],prior_id_count=len(prior),reserved_ids=ids,plants=list(range(1156100000,1156100004)),nulls=list(range(1156150000,1156150004)),gate=list(range(1156400000,1156400004)),gate_nulls=list(range(1156450000,1156450004)),eye_parent_nulls=list(range(1156300000,1156300004)),roles='First2 eligible calibration-only; next2 pilot; next4 gate. Unused1155 reserves excluded.',freshness='Disjoint accessible1151/1153/1154/1155 reservation census, including unused reserves; other in-flight metadata uncertified.'))
 (ROOT/'notes/ROTALG_20261107.md').write_text('# ROTALG — step 1156, lane 3\n\nStart 2026-11-07T00:51:17Z; conservative elapsed awake cap10,800seconds on nonsleeping Mac. One numerical worker/thread; all slow calls are timed foreground children, killed and reaped if capped. Stages0–3 are synthetic only.\n')
 before('stage0_complete');checkpoint('stage0 pins fresh books and seed reservations')
if __name__=='__main__':
 if sys.argv[1]=='stage0':stage0()
 elif sys.argv[1]=='check':before(sys.argv[2])
 else:print(json.dumps(bounded(sys.argv[1],sys.argv[2:])))
