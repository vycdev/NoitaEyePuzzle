'use strict';
// Timing wrappers only. Packet identity is checked against the excluded rehearsal.
const fs=require('fs'),Module=require('module'),D=__dirname,M=require('./machines726.cjs'),C=require('./reused705/coded705.cjs'),times={};
function wrap(obj,name,label){const original=obj[name];obj[name]=function(...args){const t=performance.now();const result=original.apply(this,args);const key=label+(name==='key'?':'+args[0]:'');times[key]=times[key]||{calls:0,seconds:0};times[key].calls++;times[key].seconds+=(performance.now()-t)/1000;return result;};}
wrap(C.B,'base','base_source_and_core');wrap(C,'source','coded_source');wrap(C,'codedKey','P5_key');wrap(M,'key','cover_key');wrap(M,'codec','coded_physical_codec');wrap(C.B,'packet','baseline_packet');wrap(C.B,'canonical','coded_and_null_detector');wrap(C.Null,'draw','protected_null');
const start=performance.now(),s=fs.readFileSync(D+'/worker726.cjs','utf8'),m=new Module(D+'/timed_worker.cjs',module);m.filename=D+'/timed_worker.cjs';m.paths=module.paths;m._compile(s,m.filename);
fs.writeFileSync(D+'/generated/profile_components.json',JSON.stringify({wall_seconds:(performance.now()-start)/1000,components:times},null,2)+'\n');
