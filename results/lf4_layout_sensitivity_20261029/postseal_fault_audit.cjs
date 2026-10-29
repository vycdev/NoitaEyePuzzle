'use strict';
// Independent post-seal audit: find histogram-only and block-only mutations that
// preserve opening, lengths, tree and no-doubles, then reach production validation.
const fs=require('fs'),W=require('./worker.cjs'),V=require('./validate.cjs');
const rows=fs.readFileSync(__dirname+'/generated/fixture.jsonl','utf8').trim().split('\n').map(JSON.parse),copy=x=>JSON.parse(JSON.stringify(x));
const h=s=>Array.from({length:83},(_,v)=>s.filter(x=>x===v).length),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),nodouble=S=>S.every(s=>s.every((v,i)=>!i||v!==s[i-1]));
const o=rows.find(r=>r.index===0&&r.cell==='baseline'&&r.truth==='LF4'&&!r.null),z=rows.find(r=>r.index===0&&r.cell==='baseline'&&r.truth==='LF4'&&r.null),opens=W.opens(o.S);let block=o.S.map(s=>s.map(()=>false));for(const q of o.H)for(let t=0;t<q.length;t++){block[q.i][q.start+t]=true;block[q.j][q.other_start+t]=true;}
function ok(S){return nodouble(S)&&same(W.tree(S),W.tree(z.S))&&S.every((s,i)=>same(s.slice(0,opens[i]+1),z.S[i].slice(0,opens[i]+1)));}
function reject(S){let a=copy(rows),r=a.find(r=>r.index===0&&r.cell==='baseline'&&r.truth==='LF4'&&r.null);r.S=S;try{V.validate(a,9,348000000)}catch(e){return e.message;}throw Error('accepted');}
let hist,blk;
for(let i=0;i<9&&!hist;i++)for(let t=opens[i]+1;t<z.S[i].length&&!hist;t++)if(!block[i][t])for(let x=0;x<83;x++){let S=copy(z.S);S[i][t]=x;if(x!==z.S[i][t]&&ok(S)){hist={i,t,x,rejected:reject(S)};break;}}
for(let i=0;i<9&&!blk;i++)for(let t=opens[i]+1;t<z.S[i].length&&!blk;t++)if(block[i][t])for(let u=opens[i]+1;u<z.S[i].length;u++)if(!block[i][u]&&z.S[i][t]!==z.S[i][u]){let S=copy(z.S);[S[i][t],S[i][u]]=[S[i][u],S[i][t]];if(ok(S)&&same(h(S[i]),h(z.S[i]))){blk={i,t,u,rejected:reject(S)};break;}}
if(!hist||!blk)throw Error('no isolated mutation');console.log(JSON.stringify({histogram_only:hist,block_only:blk,opening_tree_and_no_doubles_preserved:true,histogram_preserved_in_block_fault:true},null,2));
