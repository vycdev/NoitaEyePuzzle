// Serial stage scheduler. It waits on an owned receipt, never on other processes.
const fs=require('fs'),path=require('path'),{spawn}=require('child_process'),R=__dirname;
const stages=['preflight753.py','oracle753.py','stage3resume753.py','screen753.py','fresh753.py'];let next=Number(process.argv[2]||0);
function run(){if(next===stages.length){console.log('RESEARCH_PIPELINE_DONE');return}
 const script=stages[next++],fd=fs.openSync(path.join(R,'generated/pipeline_'+script+'.log'),'w');console.log('START',script,new Date().toISOString());
 const child=spawn(process.execPath,[path.join(R,'watch753.js'),script],{stdio:['ignore',fd,fd]});
 child.on('exit',(code,signal)=>{fs.closeSync(fd);console.log('END',script,code,signal,new Date().toISOString());if(code===0)run();else process.exitCode=code||1});
 process.once('SIGTERM',()=>{child.kill('SIGTERM');process.exit(143)});
}
if(fs.existsSync(path.join(R,'STAGE1.json')))run();else{const timer=setInterval(()=>{if(fs.existsSync(path.join(R,'STAGE1.json'))){clearInterval(timer);run()}},2000)}
