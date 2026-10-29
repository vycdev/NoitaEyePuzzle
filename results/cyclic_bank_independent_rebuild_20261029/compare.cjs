'use strict';
const fs=require('fs');
function flatten(v,p='',out={}){if(v&&typeof v==='object'){if(Array.isArray(v))v.forEach((x,i)=>flatten(x,p+'/'+i,out));else Object.keys(v).sort().forEach(k=>flatten(v[k],p+'/'+k,out));}else out[p]=v;return out;}
function compare(left,right){let id=r=>JSON.stringify([r.identity.id,r.identity.language,r.identity.stage,r.identity.trial,...r.run.pair,r.run.offset,r.run.start,r.run.length]);let unpack=rows=>{let m=new Map();for(let p of rows)for(let run of p.runs){let x={identity:p.identity,run},k=id(x);if(m.has(k))throw Error('duplicate '+k);m.set(k,flatten(x));}return m};let a=unpack(left),b=unpack(right),missing=[],extra=[],different=[];
 for(let [k,v] of a){if(!b.has(k)){missing.push(k);continue}let w=b.get(k);for(let f of new Set([...Object.keys(v),...Object.keys(w)]))if(!Object.hasOwn(v,f)||!Object.hasOwn(w,f)||typeof v[f]!==typeof w[f]||v[f]!==w[f])different.push({identity:k,field:f,left:v[f],right:w[f]});}
 for(let k of b.keys())if(!a.has(k))extra.push(k);return {status:missing.length||extra.length||different.length?'DISCREPANCY':'COMPLETE',missing,extra,different};}
if(require.main===module){try{let parse=p=>fs.readFileSync(p,'utf8').trim().split('\n').map(JSON.parse);console.log(JSON.stringify(compare(parse(process.argv[2]),parse(process.argv[3]))));}catch(e){console.log(JSON.stringify({status:'INCOMPLETE',reason:String(e)}));process.exitCode=1}}
module.exports={compare};
