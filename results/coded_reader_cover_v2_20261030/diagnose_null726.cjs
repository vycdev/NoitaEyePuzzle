'use strict';
const fs=require('fs'),Module=require('module'),path=require('path'),D=__dirname;
const file=D+'/reused705/reused611/vendor/results/marathon31_delayed_commit_20261030/block_null.cjs';
let s=fs.readFileSync(file,'utf8').replace("if(!good)throw Error('block-null rejection cap');", "if(!good)return {failed:true,body:i,pool,free,P,T,attempts,accepted};");
const m=new Module(file,module);m.filename=file;m.paths=module.paths;m._compile(s,file);
const raw=fs.readFileSync(D+'/generated/main_packets.jsonl','utf8').trim().split('\n'),p=JSON.parse(raw.at(-1));
const result=m.exports.draw(p);fs.writeFileSync(D+'/generated/null_failure_state.json',JSON.stringify({trial:p.trial,id:p.id,result},null,2)+'\n');
process.stdout.write(JSON.stringify({trial:p.trial,id:p.id,failed:result.failed,body:result.body,free:result.free?.length,pool_counts:result.pool?.reduce((s,x)=>(s[x]=(s[x]||0)+1,s),{})})+'\n');
