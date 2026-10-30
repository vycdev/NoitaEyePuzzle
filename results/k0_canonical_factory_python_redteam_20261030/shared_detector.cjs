'use strict';
// SHARED measurement only. Evaluate just the pinned detector function definitions
// in a require-free VM, with only its mechanical lcp dependency supplied.
const fs=require('fs'),path=require('path'),crypto=require('crypto'),vm=require('vm');
const root=path.resolve(__dirname,'../..'),own=path.resolve(__dirname,'generated')+path.sep;
const source=root+'/scripts/marathon8b_detector_20261029.cjs';
const b=fs.readFileSync(source);
if(crypto.createHash('sha256').update(b).digest('hex')!=='1fea672fb215dec38e7c9a64ef6888e5bd05c1059eba9d19ce8efa1c3d53cdaa')throw Error('detector pin');
const text=b.toString('utf8'),start=text.indexOf('function trimStarts('),end=text.indexOf('module.exports=');
if(start<0||end<start)throw Error('function extraction');
const lcp=(a,b)=>{let n=0;while(n<Math.min(a.length,b.length)&&a[n]===b[n])n++;return n;};
const context=vm.createContext({R:{lcp}});
vm.runInContext(text.slice(start,end),context,{timeout:10000});
const [src,dst]=process.argv.slice(2);
for(const p of [src,dst])if(!path.resolve(p).startsWith(own))throw Error('owned generated paths only');
const rows=fs.readFileSync(src,'utf8').trim().split('\n').filter(Boolean).map(JSON.parse);
const out=rows.map(q=>({trial:q.trial,H:context.detect(q.S).canonical}));
fs.writeFileSync(dst,out.map(q=>JSON.stringify(q)).join('\n')+'\n',{flag:'wx'});
