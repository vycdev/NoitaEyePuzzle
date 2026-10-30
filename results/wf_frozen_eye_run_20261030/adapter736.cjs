'use strict';
// The same loader is used for the synthetic rehearsal and the one Eye access.
const fs=require('fs');
const [source,protocol,dest,cache]=process.argv.slice(2);
const P=JSON.parse(fs.readFileSync(protocol,'utf8'));
const raw=JSON.parse(fs.readFileSync(source,'utf8'));
const S=P.standard_repository_loader.names.map(name=>raw.messages[name].values.slice(1));
if(JSON.stringify(S.map(s=>s.length))!==JSON.stringify(P.standard_repository_loader.body_lengths))throw Error('body lengths');
for(const s of S)for(const c of s)if(!Number.isInteger(c)||c<0||c>=83)throw Error('face range');
const first=[40,...Array.from({length:40},(_,i)=>i),1,41,S.length].join(' ');
fs.writeFileSync(dest,first+'\n'+S.map(s=>[s.length,...s].join(' ')).join('\n')+'\n');
fs.writeFileSync(cache,JSON.stringify(S)+'\n');
