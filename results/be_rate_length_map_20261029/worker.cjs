'use strict';
const fs=require('fs'),crypto=require('crypto');
const root='/Users/vycdev/code/NoitaEyePuzzle-lane2';
const old=require(root+'/results/tc_late_onset_20261029/worker.cjs'), TC=require(root+'/results/two_class_deck_20261029/worker.cjs'),Q=require(root+'/scripts/s2_robust_null_20261029.cjs'), R=require(root+'/scripts/related_text_models_20261025.cjs'), Books=require(root+'/scripts/repetition_structure_20261029.cjs');
const hash=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
const tree=S=>S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t)));
function random(trial,attempt,fork,tag){let h=crypto.createHash('sha256').update(JSON.stringify([226000000,trial,attempt,fork,tag])).digest(); return h.readUInt32LE(0)/4294967296;}
function measure(S){
 if(!Array.isArray(S)||S.length!==9)throw Error('invalid bodies');
 let C=[],n=[],sum=Array(83).fill(0); const open=[24,24,24,5,9,5,20,20,20];
 for(let i=0;i<9;i++){let c=Array(83).fill(0);for(const x of S[i].slice(open[i])){if(!Number.isInteger(x)||x<0||x>=83)throw Error('label');c[x]++;sum[x]++;}C.push(c);n.push(S[i].length-open[i]);}
 let N=n.reduce((a,b)=>a+b,0),bn=83*sum.reduce((a,b)=>a+b*b,0)-N*N, cross=0,nn=0;
 for(let i=0;i<9;i++)for(let j=i+1;j<9;j++){nn+=n[i]*n[j];for(let a=0;a<83;a++)cross+=C[i][a]*C[j][a];}
 let lag=Array(32).fill(0);for(let i=0;i<9;i++)for(let j=i+1;j<9;j++){let d=R.lcp(S[i],S[j]),end=Math.min(S[i].length,S[j].length);if(d>0&&d<end)for(let k=1;k<=32&&d+k<end;k++)lag[k-1]+=+(S[i][d+k]===S[j][d+k]);}
 let s=lag.reduce((a,b)=>a+b,0),e=lag.slice(0,8).reduce((a,b)=>a+b,0);return {b_num:bn,C6_num:166*cross-2*nn,den:N,S2:s,early:e,lag,E8:s?e/s:null,b:bn/N,C6:(166*cross-2*nn)/N};
}
function physical(key,S){return S.map(body=>{let deck=key.deck.slice(),out=[];for(let c of body){let a=key.read.findIndex(p=>deck[p]===c);if(a<0)throw Error('decode');out.push(a);let inv=Array(83);key.actions[a].forEach((origin,dest)=>inv[origin]=dest);let next=Array(83);deck.forEach((v,origin)=>next[inv[origin]]=v);deck=next;}return out;});}
function scatterEncode(key,pt){return pt.map(body=>{let deck=key.deck.slice(),out=[];for(let a of body){out.push(deck[key.read[a]]);let inv=Array(83);key.actions[a].forEach((origin,dest)=>inv[origin]=dest);let next=Array(83);deck.forEach((v,origin)=>next[inv[origin]]=v);deck=next;}return out;});}
function plan(base,book,trial,p,L){let rejected=[],F=old.forks();if(!p)return {pt:base.map(x=>x.slice()),attempts:1,rejected,edits:[],last:[]};
 for(let attempt=1;attempt<=100000;attempt++){let pt=base.map(x=>x.slice()),last=base.map(x=>x.map(()=>-1)),edits=[];
 for(let fidx=0;fidx<F.length;fidx++){let f=F[fidx],active=random(trial,attempt,fidx,'active')<p,child=Math.floor(random(trial,attempt,fidx,'child')*f.children.length),start=Math.floor(random(trial,attempt,fidx,'fragment')*(book.text.length-L+1));let tokens=Array.from(book.text.slice(start,start+L),x=>book.alphabet.indexOf(x));let e={fork:f.fork,child,members:f.children[child],at:f.fork+1,start,tokens,active};edits.push(e);if(active)for(let i of e.members)for(let k=0;k<L&&e.at+k<pt[i].length;k++){pt[i][e.at+k]=tokens[k];last[i][e.at+k]=fidx;}}
 let ok=JSON.stringify(tree(pt))===JSON.stringify(R.PREFIX);if(ok)return {pt,attempts:attempt,rejected,edits,last};rejected.push(edits);
 }throw Error('attempt cap');}
function encode(key,pt){let S=pt.map(x=>TC.codec(key,x).out);R.eq(physical(key,S),pt);R.eq(S.map(x=>x.length),R.LENGTHS);R.eq(tree(S),R.PREFIX);R.assert(S.every(x=>x.every((v,i)=>v>=0&&v<83&&(!i||v!==x[i-1]))),'no double');R.eq(S,scatterEncode(key,pt));return S;}
function group(trial, cells){let source=Q.source(trial,'A'),book=Books.load()[trial%9],key=TC.makeKey({trial,m:16,level:3,c:.015673386},source.alphabet.length),baseline=source.pt,baseS=encode(key,baseline);let rows=[];
 let base={trial,language:trial%9<3?'en':'fi',book:source.book,key,pt:baseline,S:baseS,events:source.events,metrics:measure(baseS),key_hash:hash(key),source_hash:hash(baseline),id:'T0'};rows.push(base);
 for(let [p,L] of cells){let z=plan(baseline,book,trial,p,L),S=encode(key,z.pt);let changed=z.pt.reduce((n,a,i)=>n+a.reduce((s,v,j)=>s+(v!==baseline[i][j]),0),0);rows.push({trial,language:base.language,book:base.book,id:'cell',p,L,key_hash:base.key_hash,baseline_hash:base.source_hash,pt:z.pt,S,metrics:measure(S),attempts:z.attempts,rejected:z.rejected,edits:z.edits,last:z.last,changed});}
 return rows;}
function alloc(start,n){let en=[],fi=[];for(let t=start;en.length<n/2||fi.length<n/2;t++){let a=t%9<3?en:fi;if(a.length<n/2)a.push(t);}return en.flatMap((x,i)=>[x,fi[i]]);}
function writeRows(path,rows){let fd=fs.openSync(path,'wx');for(let row of rows)fs.writeSync(fd,JSON.stringify(row)+'\n');fs.closeSync(fd);}
function main(){let [mode,out]=process.argv.slice(2);if(!mode||!out)throw Error('usage');if(mode==='replay'){let lines=fs.readFileSync(root+'/results/tc_late_onset_20261029/generated/pilot_packets.jsonl','utf8').trim().split('\n').map(JSON.parse),sel=lines.filter(x=>['TB3','TB6'].includes(x.id)).slice(0,4);for(let x of sel){let q={id:x.id,trial:x.trial,m:x.m,level:x.level,c:x.c,stage:x.stage};R.eq(old.packet(q),x);}writeRows(out,sel.map(x=>({id:x.id,trial:x.trial,ok:true})));return;}
 let n=mode==='pilot'?8:mode==='main'?32:0;if(!n)throw Error('mode');let cells=mode==='pilot'?[[0,1],[0,12],[1,1],[1,3],[1,6],[1,12]]:[0,.25,.5,1].flatMap(p=>[1,3,6,12].map(L=>[p,L]));let fd=fs.openSync(out,'wx');for(let trial of alloc(mode==='pilot'?226010000:226000000,n)){for(let row of group(trial,cells))fs.writeSync(fd,JSON.stringify(row)+'\n');process.stderr.write('group '+trial+'\n');}fs.closeSync(fd);}
module.exports={measure,physical,group,alloc,writeRows,plan};if(require.main===module)main();
