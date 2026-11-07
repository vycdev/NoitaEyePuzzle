"""Read-only own-process checks and foreground bounded children for ROTDEC."""
from rd1155_common import *
import ctypes
def processes():
 proc=ctypes.CDLL('/usr/lib/libproc.dylib',use_errno=True);libc=ctypes.CDLL(None,use_errno=True)
 buf=(ctypes.c_int*32768)();n=proc.proc_listpids(4,os.getuid(),buf,ctypes.sizeof(buf));assert n>0
 rows=[];unavailable=[]
 for pid in [p for p in buf[:n//4] if p]:
  path=ctypes.create_string_buffer(4096);proc.proc_pidpath(pid,path,len(path))
  if not any(x in path.value.lower() for x in [b'python',b'rd1155',b'fd3']):continue
  mib=(ctypes.c_int*3)(1,49,pid);data=ctypes.create_string_buffer(65536);size=ctypes.c_size_t(len(data))
  if libc.sysctl(mib,3,data,ctypes.byref(size),None,0):unavailable.append(pid);continue
  argc=int.from_bytes(data.raw[:4],'little');args=[x.decode(errors='replace') for x in data.raw[4:size.value].split(b'\0') if x][:argc+1]
  if any('rd1155' in x or 'NoitaEyePuzzle-lane3' in x for x in args):rows.append(dict(pid=pid,args=args))
 return dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),method='Read-only libproc UID inventory plus KERN_PROCARGS2; ps denied',own_jobs=rows,unavailable_candidates=unavailable)
def before(stage):
 row=processes();assert not row['unavailable_candidates'],row
 assert all(r['pid']==os.getpid() for r in row['own_jobs']),('OWN_WORKER_OVERLAP',row)
 row.update(stage=stage,active_numerical_children_before_launch=0,numerical_worker_limit=1)
 with (R/'PROCESS1155.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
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
 with (R/'CALLS1155.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
 print(json.dumps({k:v for k,v in row.items() if k not in ['stdout','stderr']}),flush=True)
 if status=='ERROR':print(err,flush=True)
 return row
def stage0():
 before('stage0_pins')
 base=ROOT/'results/famdiv3b_1153_20261106'
 ps=[pin(base/f'{x}1153.json') for x in ['ROTOR83_CLASSDEF','ROTOR_DRAFT','ROTOR_COUNTGATE','ROTOR_VALIDATION_AMENDMENT','ROTOR_S3_CERTIFICATE']]
 others=[ROOT/'results/chainkey_1144_20261106/OPENINGTREE1144.json',ROOT/'scripts/fd3b_1153_nulls.py',ROOT/'scripts/fd3b_1153_readability.py',ROOT/'scripts/m96_1141_source.py']
 write(R/'PINS1155.json',dict(start_utc=START.isoformat(),hard_awake_seconds=10800,rotor=ps,other=[pin(p) for p in others],packet_sha256_only=PACKET_SHA,no_Eye_import=True,owner_gate='>=3/4 fresh cases >=98% correct, every residual certified legal ciphertext-equivalent, exact complete reencryption; matched nulls unreadable.',input_scope='Only 1151/1154 reservation metadata exceptions; no other protected task inputs.'))
 paths=[base/'RESERVATIONS1153.json',ROOT/'results/srcdec_1151_20261106/RESERVATIONS1151.json',ROOT/'results/tcdec_1154_20261106/RESERVATIONS1154.json']
 prior=set();meta=[]
 for p in paths:
  x=read(p);meta.append(pin(p))
  for k in ['prior_used_or_reserved_ids','prior_used_ids','reserved_ids','used_ids']:prior.update(x.get(k,[]))
  for k in ['sources','books']:prior.update(b['book'] for b in x.get(k,[]))
 ids=[i for i in range(74100,76000) if i not in prior][:60]
 write(R/'RESERVATIONS1155.json',dict(status='RESERVED_BEFORE_SOURCE_OR_PLANT_GENERATION',reservation_metadata=meta,prior_id_count=len(prior),reserved_ids=ids,plants=list(range(1155100000,1155100004)),nulls=list(range(1155150000,1155150004)),gate=list(range(1155400000,1155400004)),gate_nulls=list(range(1155450000,1155450004)),eye_parent_nulls=list(range(1155300000,1155300004)),roles='First2eligible books pilot; next4reserved gate. No gate source text used before a gate freeze.',freshness='Disjoint accessible1151prior-ID census plus1153/1154reservations. Missing or in-flight task metadata remains uncertified.'))
 (ROOT/'notes/ROTDEC_20261107.md').write_text('# ROTDEC — step 1155, lane 3\n\nStart 2026-11-07T00:09:54Z; conservative elapsed awake cap 10,800 seconds on the nonsleeping Mac. One numerical worker/thread; every slow child is foreground, timed, killed/reaped if capped. Stages 0–3 use only synthetic puzzle messages.\n\nStage 0 pins the unchanged 1153 rotor definitions, counting prices, draft and validation amendment. Only the explicitly requested reservation metadata is read from the protected 1151/1154 result directories. Fresh books and all seed namespaces are reserved before generation. The sandbox denies ps; a read-only libproc process inventory checks the owned worker limit instead.\n')
 before('stage0_complete');checkpoint('stage0 pins and fresh source seed reservations')
if __name__=='__main__':
 if sys.argv[1]=='stage0':stage0()
 elif sys.argv[1]=='check':before(sys.argv[2] if len(sys.argv)>2 else 'manual_check')
 else:print(json.dumps(bounded(sys.argv[1],sys.argv[2:])))
