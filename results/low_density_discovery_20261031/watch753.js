// Own-child-only startup monitor, also protecting Python controllers.
const fs=require('fs'),path=require('path'),{spawn,execFileSync}=require('child_process');
const R=__dirname,script=process.argv[2],args=process.argv.slice(3);let attempt=0;
function launch(){
 const stem=path.basename(script,'.py')+'_outer'+attempt,log=path.join(R,'generated',stem+'.log');const fd=fs.openSync(log,'w');
 const child=spawn('/Users/vycdev/eyeloop/venv/bin/python',['-B',path.join(R,script),...args],{stdio:['ignore',fd,fd],env:{...process.env,PYTHONDONTWRITEBYTECODE:'1',OMP_NUM_THREADS:'1',OPENBLAS_NUM_THREADS:'1',MKL_NUM_THREADS:'1',VECLIB_MAXIMUM_THREADS:'1',NUMEXPR_NUM_THREADS:'1',TMPDIR:path.join(R,'generated/tmp')}});
 const start=Date.now();let stalled=false;
 const timer=setInterval(()=>{
  if(fs.readFileSync(log,"utf8").includes("CONTROLLER_READY_753")){clearInterval(timer);return}

  if(Date.now()-start<90000)return;
  let s;try{s=execFileSync('/bin/ps',['-p',String(child.pid),'-o','time='],{encoding:'utf8'}).trim()}catch{return}
  const parts=s.split(':').map(Number);let cpu=0;for(const p of parts)cpu=cpu*60+p;
  if(cpu>=1)return;
  stalled=true;clearInterval(timer);child.kill('SIGTERM');
  const text=fs.readFileSync(log,'utf8'),lines=text.split('\n');const trace=lines.reverse().find(s=>s.includes('File '))||(text.includes('ENTRY_753')?'no traceback':'no marker');
  const row={stem:script,attempt,status:'STARTUP_STALL',wall:(Date.now()-start)/1000,cpu,traceback_line:trace,log:path.relative(R,log),scope:'controller'};
  fs.appendFileSync(path.join(R,'STARTUP_STALLS.jsonl'),JSON.stringify(row)+'\n');console.log(JSON.stringify(row));
 },5000);
 child.on('exit',(code,signal)=>{clearInterval(timer);fs.closeSync(fd);if(stalled&&attempt<2){attempt++;launch()}else if(stalled){console.log('NOT_RUN: third controller startup stall');process.exitCode=2}else{console.log(fs.readFileSync(log,'utf8'));process.exitCode=code|| (signal?1:0)}});
 process.on('SIGTERM',()=>{child.kill('SIGTERM');process.exit(143)});
}
launch();
