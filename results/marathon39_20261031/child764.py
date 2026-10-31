"""Serial pipe child watchdog. CPU values are emitted by that child itself."""
from common764 import *
import subprocess,selectors

def node_child(script,args,tag):
 log=G/(tag+'.log');original=P/'generated'/('node_'+tag+'_transport.cjs')
 # Pinned require remains untouched; interception only emits own CPU after writes.
 original.write_text("process.stdout.write('764_NODE_MARKER\\n');const fs=require('fs'),orig=fs.writeSync;let stamp=Date.now();process.stdout.write('764_NODE_CPU '+((process.cpuUsage().user+process.cpuUsage().system)/1e6)+'\\n');fs.writeSync=function(...a){const z=orig.apply(fs,a);if(Date.now()-stamp>=1000){stamp=Date.now();orig(2,'764_NODE_CPU '+((process.cpuUsage().user+process.cpuUsage().system)/1e6)+'\\n');}return z;};process.argv="+canon(['node',str(script),*map(str,args)])+";require(process.argv[1]);process.stdout.write('764_NODE_CPU '+((process.cpuUsage().user+process.cpuUsage().system)/1e6)+'\\n');\n")
 for attempt in range(3):
  p=subprocess.Popen(['node','--single-threaded','--v8-pool-size=1',str(original)],stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=False);start=time.monotonic();cpu=None;checked=False;buf=b'';selector=selectors.DefaultSelector();selector.register(p.stdout,selectors.EVENT_READ);stalled=False
  with log.open('ab')as f:
   while p.poll()is None:
    for key,_ in selector.select(timeout=1):
     chunk=os.read(key.fd,65536)
     if chunk:
      f.write(chunk);f.flush();buf+=chunk;lines=buf.split(b'\n');buf=lines.pop()
      for line in lines:
       if line.startswith(b'764_NODE_CPU '):cpu=float(line.split()[1])
    if not checked and time.monotonic()-start>=90:
     checked=True
     if cpu is not None and cpu<1:
      p.kill();p.wait();stalled=True
      with(P/'STARTUP_STALL.jsonl').open('a')as out:out.write(canon(dict(event='STARTUP_STALL',child=tag,attempt=attempt,cpu=cpu,wall=time.monotonic()-start,relaunch=attempt<2))+'\n')
   f.write(p.stdout.read());selector.close()
  if not stalled:assert p.returncode==0,(tag,log.read_text()[-2000:]);return dict(cpu=cpu,wall=time.monotonic()-start,attempt=attempt)
 raise RuntimeError('three STARTUP_STALL attempts '+tag)
