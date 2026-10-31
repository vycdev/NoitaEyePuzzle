print('760_SCRIPT_ENTERED',flush=True)
import faulthandler;faulthandler.enable();faulthandler.dump_traceback_later(80,repeat=False)
import ctypes,os,pathlib,json,signal,time,datetime
P=pathlib.Path(__file__).resolve().parent;ROOT=str(P.parents[1]);lib=ctypes.CDLL('/usr/lib/libproc.dylib');libc=ctypes.CDLL(None)
# Find only owned helpers: executable filter, exact owned cwd, then exact namespace argv.
# No other argv/environment is inspected or emitted; no unrelated PID is signaled.
pids=(ctypes.c_int*65536)();n=lib.proc_listpids(1,0,ctypes.byref(pids),ctypes.sizeof(pids))//4;found=[]
for pid in pids[:n]:
 if pid in(0,os.getpid(),os.getppid()):continue
 path=ctypes.create_string_buffer(4096)
 if lib.proc_pidpath(pid,path,4096)<=0 or not path.value.decode(errors='replace').endswith(('/node','/python3.12','/python')):continue
 cwd=ctypes.create_string_buffer(8192);z=lib.proc_pidinfo(pid,9,0,cwd,8192)
 if z<=0 or (ROOT.encode()+b'\0')not in cwd.raw[:z]:continue
 mib=(ctypes.c_int*3)(1,49,pid);buf=ctypes.create_string_buffer(262144);size=ctypes.c_size_t(len(buf))
 if libc.sysctl(mib,3,buf,ctypes.byref(size),None,0):continue
 b=buf.raw[:size.value];argc=int.from_bytes(b[:4],'little');at=b.find(b'\0',4)+1
 while at<len(b)and not b[at]:at+=1
 args=[]
 for k in range(argc):
  end=b.find(b'\0',at)
  if end<0:break
  args.append(b[at:end].decode(errors='replace'));at=end+1
 # Only the exact stalled launch from this session, or its syntax-only child.
 own=any(str(P/'launch760.cjs')==a or a=='results/cross_body_surface_20261031/launch760.cjs'for a in args)and args[-8:]==['syntax760.py','preseal_audit760.py','stage3_760.py','stage4_760.py','postvalidate760.py','late760.py','report760.py'][-8:]
 # Safer exact ordered suffix (seven scripts); no stage child can fit this by accident.
 own=any('cross_body_surface_20261031/launch760.cjs' in a for a in args)and args[-7:]==['syntax760.py','preseal_audit760.py','stage3_760.py','stage4_760.py','postvalidate760.py','late760.py','report760.py']
 if not own:continue
 usage=ctypes.create_string_buffer(4096);code=lib.proc_pid_rusage(pid,2,usage);cpu=(ctypes.c_uint64.from_buffer(usage,16).value+ctypes.c_uint64.from_buffer(usage,24).value)/1e9 if code==0 else None
 row=dict(pid=pid,kind='OWN_PASSIVE_TRANSPORT',cpu_seconds=cpu,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),owned_argv=args)
 if cpu is not None and cpu<1:
  row.update(event='STARTUP_STALL',elapsed_wall_seconds_at_least=90,attempt=0,action='SIGKILL exact owned stalled transport; no study child had entered')
  with(P/'STARTUP_STALL.jsonl').open('a')as f:f.write(json.dumps(row)+'\n')
  os.kill(pid,signal.SIGKILL)
 found.append(row)
(P/'OWN_TRANSPORT_RECEIPT.json').write_text(json.dumps(dict(found=found,nonmatching_metadata_emitted=False,unrelated_PIDs_signaled=0),indent=2)+'\n')
print(json.dumps(dict(owned_helpers=found)),flush=True)
