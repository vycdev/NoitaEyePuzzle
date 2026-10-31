'use strict';
// Passive transport only. One study child, all numerical libraries limited to one thread.
const cp=require('child_process'),fs=require('fs'),path=require('path');
const D=__dirname,G=path.join(D,'generated');
async function run(spec){
 const [script,...args]=spec.split(':');
 for(let attempt=0;attempt<3;attempt++){
  const log=fs.createWriteStream(path.join(G,spec.replace(/[^\w.-]/g,'_')+'.'+attempt+'.log'));
  let stall=false,cpuProof=0;
  const code=await new Promise((resolve,reject)=>{
   const env={...process.env,OMP_NUM_THREADS:'1',OPENBLAS_NUM_THREADS:'1',VECLIB_MAXIMUM_THREADS:'1',MKL_NUM_THREADS:'1',NUMEXPR_NUM_THREADS:'1',UV_THREADPOOL_SIZE:'1',TMPDIR:path.join(G,'tmp'),XDG_CACHE_HOME:path.join(G,'cache'),EDIT_NAMESPACE:'760000000'};
   const p=cp.spawn('/Users/vycdev/eyeloop/venv/bin/python',['-I','-S','-B',path.resolve(D,'../key_selected_return_20261031/boot754.py'),path.join(D,script),...args],{cwd:path.resolve(D,'../..'),env,stdio:['pipe','pipe','pipe']});
   fs.appendFileSync(path.join(D,'CHILD_STARTS.jsonl'),JSON.stringify({script,attempt,pid:p.pid,utc:new Date().toISOString()})+'\n');
   p.stdin.end();p.stdout.on('data',b=>{const z=b.toString().match(/CPU_SECONDS=([0-9.]+)/g);if(z)for(const q of z)cpuProof=Math.max(cpuProof,Number(q.split('=')[1]));log.write(b);process.stdout.write(b)});p.stderr.on('data',b=>{log.write(b);process.stderr.write(b)});
   const timer=setTimeout(()=>{
    if(cpuProof>=1)return;
    // Probe only this owned child through the native libproc API. No process-list scan.
    const q=cp.spawn('/Users/vycdev/eyeloop/venv/bin/python',['-I','-S','-B',path.resolve(D,'../key_selected_return_20261031/boot754.py'),path.join(D,'cpu_probe760.py'),String(p.pid)],{cwd:path.resolve(D,'../..'),env,stdio:['pipe','pipe','pipe']});q.stdin.end();let out='';q.stdout.on('data',b=>out+=b);q.stderr.on('data',b=>log.write(b));q.on('exit',c=>{const m=out.match(/OWN_CHILD_CPU=([0-9.]+)/);if(!m){fs.appendFileSync(path.join(D,'WATCHDOG_EVENTS.jsonl'),JSON.stringify({script,pid:p.pid,event:'CPU_PROBE_UNAVAILABLE',code:c,output:out})+'\n');return;}const sec=Number(m[1]);if(sec<1&&p.exitCode===null){stall=true;fs.appendFileSync(path.join(D,'STARTUP_STALL.jsonl'),JSON.stringify({event:'STARTUP_STALL',script,attempt,pid:p.pid,cpu_seconds:sec,wall_seconds:90,utc:new Date().toISOString()})+'\n');p.kill('SIGKILL');}});
   },90000);
   p.on('error',e=>{clearTimeout(timer);reject(e)});p.on('exit',c=>{clearTimeout(timer);log.end();resolve(c)});
  });
  if(!stall){if(code)throw Error(script+' exit '+code);return;}
 }
 throw Error('STARTUP_STALL retry limit '+spec);
}
(async()=>{for(const s of process.argv.slice(2))await run(s)})().catch(e=>{console.error(e);process.exitCode=1});
