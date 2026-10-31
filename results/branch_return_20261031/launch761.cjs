'use strict';
const cp=require('child_process'),fs=require('fs'),path=require('path'),P=__dirname;
const script=process.argv[2],args=process.argv.slice(3);let retries=0;
function start(){let marked=false,finished=false;const t=Date.now(),p=cp.spawn('/Users/vycdev/eyeloop/venv/bin/python',['-I','-S','-B','-c',`print('ENTRY761',flush=True);import faulthandler;faulthandler.enable();import sys,runpy;sys.argv=sys.argv[1:];runpy.run_path(sys.argv[0],run_name='__main__')`,path.resolve(P,'../key_selected_return_20261031/boot754.py'),path.resolve(P,script),...args],{cwd:path.resolve(P,'../..'),stdio:['pipe','pipe','pipe'],env:{...process.env,OMP_NUM_THREADS:'1',OPENBLAS_NUM_THREADS:'1',VECLIB_MAXIMUM_THREADS:'1',MKL_NUM_THREADS:'1',UV_THREADPOOL_SIZE:'1'}});p.stdin.end();
p.stdout.on('data',b=>{if(b.toString().includes('ENTRY761'))marked=true;process.stdout.write(b)});p.stderr.on('data',b=>process.stderr.write(b));
const timer=setTimeout(()=>{if(finished)return;let cpu=999;try{let v=cp.execFileSync('/bin/ps',['-p',String(p.pid),'-o','time='],{encoding:'utf8'}).trim().split(':').map(Number);cpu=v.reduce((a,b)=>a*60+b,0)}catch(e){}if(cpu<1){fs.appendFileSync(path.join(P,'STARTUP_STALL.jsonl'),JSON.stringify({event:'STARTUP_STALL',script,pid:p.pid,wall_seconds:(Date.now()-t)/1000,cpu_seconds:cpu,relaunch:retries<2,utc:new Date().toISOString()})+'\n');p.kill('SIGKILL');}},90000);
p.on('exit',(code,sig)=>{finished=true;clearTimeout(timer);if(sig==='SIGKILL'&&retries++<2)start();else process.exitCode=code===0?0:1;});}
start();
