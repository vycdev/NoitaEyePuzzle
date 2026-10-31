// LATE_DESCRIPTIVE fresh-interpreter import calibration. Run only between stages.
const fs = require('fs');
const path = require('path');
const {spawn} = require('child_process');
const R = __dirname;
const start = new Date().toISOString();
const t0 = performance.now();
const env = {...process.env, TMPDIR:path.join(R,'generated/tmp'),PYTHONDONTWRITEBYTECODE:'1'};
for (const k of ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS']) env[k]='1';
const code = "import time; print('BOOT',flush=True); import pathlib,json; print('STDLIB',flush=True); import numpy; print('NUMPY',flush=True); import scipy; print('SCIPY',flush=True); from ortools.sat.python import cp_model; print('ORTOOLS',flush=True)";
const child=spawn('/Users/vycdev/eyeloop/venv/bin/python',['-B','-X','importtime','-c',code],{env});
let stdout='',stderr='',timedout=false,killer;
child.stdout.on('data',x=>stdout+=x); child.stderr.on('data',x=>stderr+=x);
const timer=setTimeout(()=>{timedout=true;child.kill('SIGTERM');killer=setTimeout(()=>child.kill('SIGKILL'),2000);},60000);
child.on('close',(code,signal)=>{
 clearTimeout(timer);if(killer)clearTimeout(killer);
 fs.writeFileSync(path.join(R,'generated/bootcal.stdout.log'),stdout);
 fs.writeFileSync(path.join(R,'generated/bootcal.imports.log'),stderr);
 const row={role:'DESCRIPTIVE',status:'LATE_DESCRIPTIVE',utc_start:start,utc_end:new Date().toISOString(),wall_seconds:(performance.now()-t0)/1000,cap:60,timedout,code,signal,checkpoints:stdout.trim().split('\n').filter(Boolean),workload:'fresh absolute Python startup, stdlib, numpy, scipy, ortools; one thread; no packet or answer'};
 fs.writeFileSync(path.join(R,'BOOT_CALIBRATION.json'),JSON.stringify(row,null,2)+'\n');
 console.log(JSON.stringify(row));
});
