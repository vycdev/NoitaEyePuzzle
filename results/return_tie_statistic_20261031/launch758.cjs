'use strict';
// Passive pipe transport, no numerical worker pool. Optional script arguments
// follow colon separators (only simple owned child names are used).
const cp=require('child_process'),fs=require('fs'),path=require('path');
async function main(){for(const spec of process.argv.slice(2)){
 const [s,...args]=spec.split(':'),log=fs.createWriteStream(path.join(__dirname,'generated',spec.replace(/[^a-zA-Z0-9_.-]/g,'_')+'.pipe.log'),{flags:'wx'});
 await new Promise((resolve,reject)=>{const p=cp.spawn('/Users/vycdev/eyeloop/venv/bin/python',['-I','-S','-B',path.resolve(__dirname,'../key_selected_return_20261031/boot754.py'),path.join(__dirname,s),...args],{cwd:path.resolve(__dirname,'../..'),stdio:['pipe','pipe','pipe']});p.stdin.end();p.stdout.on('data',b=>{log.write(b);process.stdout.write(b)});p.stderr.on('data',b=>{log.write(b);process.stderr.write(b)});p.on('error',reject);p.on('exit',c=>{log.end();c?reject(Error(s+' exit '+c)):resolve()});
 });
}}
main().catch(e=>{console.error(e);process.exitCode=1});
