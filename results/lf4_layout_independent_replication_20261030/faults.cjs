'use strict';
const fs=require('fs'),w=require('./worker.cjs'),V=require('./validate.cjs'),F=require('./factory.cjs');
const rows=fs.readFileSync(__dirname+'/generated/fixture.jsonl','utf8').trim().split('\n').map(JSON.parse),copy=x=>JSON.parse(JSON.stringify(x));
const outcomes={};function reject(name,mut){let r=copy(rows);mut(r);try{V.validate(r,4,359000000);throw Error('not rejected');}catch(e){if(e.message==='not rejected')throw e;outcomes[name]=e.message;}}
const get=(r,cell,id,isnull)=>r.find(x=>x.index===0&&x.cell===cell&&x.truth===id&&x.null===isnull);
reject('wrong_layout',r=>{get(r,'length','LF4',false).depths[1]=24;});
reject('duplicate',r=>{r[1]=copy(r[0]);});
reject('missing',r=>{r.pop();});
reject('broken_shared_key',r=>{let x=get(r,'baseline','K0',false);[x.key.read[0],x.key.read[1]]=[x.key.read[1],x.key.read[0]];x.key_hash=F.sha(x.key);});
reject('rehash_physical',r=>{let x=get(r,'baseline','LF4',false);x.pt[0][50]=(x.pt[0][50]+1)%27;x.source_hash=F.sha(x.pt);});
reject('invalid_history',r=>{let x=get(r,'baseline','LF4',false);x.S[0][50]=(x.S[0][50]+1)%83;});
reject('null_histogram',r=>{let x=get(r,'baseline','LF4',true);x.S[0][90]=(x.S[0][90]+1)%83;});
reject('null_block',r=>{let o=r.find(x=>x.index===1&&x.cell==='baseline'&&x.truth==='LF4'&&!x.null),x=r.find(x=>x.index===1&&x.cell==='baseline'&&x.truth==='LF4'&&x.null),h=o.H[0];if(!h)throw Error('no block');let t=h.start+Math.floor(h.length/2),u=x.S[h.i].findIndex((v,j)=>j>80&&v!==x.S[h.i][t]);[x.S[h.i][t],x.S[h.i][u]]=[x.S[h.i][u],x.S[h.i][t]];});
reject('baseline_open_mask',r=>{let o=get(r,'depth','LF4',false),x=get(r,'depth','LF4',true);let op=w.opens(o.S),old=[24,24,24,5,9,5,20,20,20],i=op.findIndex((v,j)=>v>old[j]);if(i<0)throw Error('fixture must vary protected site');x.S[i][op[i]]=x.S[i][op[i]]===0?1:0;});
const choices=w.assignments(), extreme=w.lengths.slice().sort((a,b)=>a-b),tests=[];
for(let i=0;i<2;i++)for(const d of choices)for(const l of [extreme,extreme.slice().reverse()]){let s=w.source(359000000,i,d,l);F.eq(w.tree(s.pt),w.targets(d));tests.push({language:s.language,depths:d,lengths:l,targets:w.tree(s.pt)});}
console.log(JSON.stringify({legal_assignments:choices,extreme_cases:tests.length,semantic_rejections:outcomes,targets_all_36:true},null,2));
