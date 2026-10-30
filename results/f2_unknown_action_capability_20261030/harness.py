from common import *
from replay import replay
import subprocess,selectors,ctypes,sys
libproc=ctypes.CDLL('/usr/lib/libproc.dylib');libproc.proc_pidinfo.argtypes=[ctypes.c_int,ctypes.c_int,ctypes.c_uint64,ctypes.c_void_p,ctypes.c_int]
def resident(pid):
 # macOS public PROC_PIDTASKINFO: first fields virtual_size,resident_size.
 b=ctypes.create_string_buffer(4096);got=libproc.proc_pidinfo(pid,4,0,b,len(b))
 return ctypes.c_uint64.from_buffer(b,8).value if got>=16 else 0

def run_case(label,p,fixed,encoding,cap,group,extra_env=None):
 clock('before '+group+' '+label)
 packet=G/(label+'.packet.json');fp=G/(label+'.fixed.json');op=G/(label+'.out.json');lp=G/(label+'.log')
 save(str(packet.relative_to(O)),p);save(str(fp.relative_to(O)),fixed)
 args=[PY,'-B',str(O/'worker.py'),str(packet),str(op),'--encoding',encoding,'--cap',str(cap),'--fixed',str(fp)]
 t=time.monotonic();peak=0;reason=None
 with lp.open('wb') as log:
  child=subprocess.Popen(args,env={**ENV,**(extra_env or {})},stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
  sel=selectors.DefaultSelector();sel.register(child.stdout,selectors.EVENT_READ)
  while child.poll() is None:
   events=sel.select(timeout=1)
   for key,mask in events:
    data=os.read(key.fd,65536)
    if data:log.write(data)
    else:sel.unregister(key.fileobj)
   peak=max(peak,resident(child.pid))
   if peak>=int(7.5*1024**3):reason='own-worker 7.5GiB RSS guard for hard 8GiB limit'
   elif time.monotonic()-t>cap+2:reason='own-worker cap+2s watchdog'
   if reason:child.kill();break
  child.wait();sel.close();child.stdout.close()
 elapsed=time.monotonic()-t
 if reason:
  pp=Path(str(op)+'.progress.json');last=json.loads(pp.read_text()) if pp.exists() else {}
  save(str(op.relative_to(O)),dict(status='UNKNOWN',reason=reason,last_progress=last,max_observed_resident_bytes=peak))
 assert op.exists(),(label,child.returncode,lp.read_text())
 if child.returncode and not reason:raise RuntimeError((label,child.returncode,lp.read_text()))
 seal=dict(label=label,path=str(op.relative_to(O)),sha256=sha(op),bytes=op.stat().st_size,utc=dt.datetime.now(dt.timezone.utc).isoformat())
 with (O/'OUTPUT_SEALS.jsonl').open('a') as f:f.write(json.dumps(seal)+'\n')
 row=dict(label=label,group=group,encoding=encoding,cap_seconds=cap,process_seconds=elapsed,observed_resident_bytes=peak,input_path=str(packet.relative_to(O)),input_sha256=sha(packet),fixed_path=str(fp.relative_to(O)),fixed_sha256=sha(fp),seal=seal)
 clock('checkpoint '+group+' '+label+' output sealed');return row

def finalize(records,destination):
 seen=set();rows=[]
 for record in records:
  label=record['label'];assert label not in seen;seen.add(label)
  seal=record['seal'];path=O/seal['path'];assert sha(path)==seal['sha256'] and path.stat().st_size==seal['bytes']
  pp=O/record['input_path'];assert sha(pp)==record['input_sha256'];p=json.loads(pp.read_text())
  fp=O/record['fixed_path'];assert sha(fp)==record['fixed_sha256']
  output=json.loads(path.read_text());assert output['status'] in ('SAT','UNSAT','UNKNOWN'),output
  fit=output['status']=='SAT';check=None
  if fit:
   check=replay(output['key'],p);assert all(encrypt(output['key'],b['pt'])==b['ct'] for b in p['known'])
   fixed=json.loads(fp.read_text())
   assert all(output['key'][name]==value for name,value in fixed.items() if name not in ('U','deck_unknown'))
   if 'U' in fixed:assert all(u is None or output['key']['U'][a]==u for a,u in enumerate(fixed['U']))
  stats={k:v for k,v in output.items() if k!='key'}
  rows.append(dict(**record,fit=fit,replay=check,search=stats))
 result=dict(complete=True,attempted=len(rows),solved=sum(x['fit'] for x in rows),replayed_characters=sum(x['replay']['independent_decoded_characters'] for x in rows if x['fit']),cases=rows)
 save(destination,result);return result

def table(result,destination):
 lines=['| Case | Encoding | Status | Fit | Seconds | Peak GiB | Conflicts | Variables | Clauses |','|---|---|---|---:|---:|---:|---:|---:|---:|']
 for r in result['cases']:
  s=r['search'];t=s.get('last_progress',s);peak=max(s.get('max_resident_bytes',0),r['observed_resident_bytes'])/1024**3
  lines.append(f"| {r['label']} | {r['encoding']} | {s['status']} | {int(r['fit'])} | {r['process_seconds']:.3f} | {peak:.3f} | {t.get('solver',{}).get('conflicts','?')} | {t.get('variables','?')} | {t.get('original_clauses','?')} |")
 (O/destination).write_text('\n'.join(lines)+'\n')
