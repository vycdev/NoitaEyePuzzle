'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto'),ROOT='/Users/vycdev/code/NoitaEyePuzzle-lane2';
const seen=new Set(),orig=fs.readFileSync;
fs.readFileSync=function(p,...args){if(typeof p==='string'){const s=path.resolve(p);if(/\/scratch\/|\/data\/derived\/messages\.json|EYE_REPEAT_MAP|EYE_INPUT|\/MAPS\.json|flat_hazard_theory|tc_flat_hazard|o3_redteam|shared_four|be_opening_tree|tc_be3_redteam/.test(s))throw Error('forbidden '+s);seen.add(s);}return orig.call(this,p,...args);};
const E=require('./encoders.cjs'),TC=require(ROOT+'/results/two_class_deck_20261029/worker.cjs'),Q=require(ROOT+'/scripts/s2_robust_null_20261029.cjs'),R=require(ROOT+'/scripts/related_text_models_20261025.cjs'),Books=require(ROOT+'/scripts/repetition_structure_20261029.cjs'),D=require(ROOT+'/scripts/marathon8b_detector_20261029.cjs');
const B=require('/Users/vycdev/code/NoitaEyePuzzle/scripts/b_decomposition_20261029.cjs');
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex'),tree=S=>S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t)));
function forks(){const pair=E.ids(9).map(()=>Array(9).fill(0));let z=0,out=[];for(let i=0;i<9;i++)for(let j=i+1;j<9;j++)pair[i][j]=pair[j][i]=R.PREFIX[z++];for(let t=0;t<=24;t++){const done=new Set();for(let i=0;i<9;i++)if(!done.has(i)){const parent=E.ids(9).filter(j=>j===i||pair[i][j]>=t);parent.forEach(j=>done.add(j));const children=[],used=new Set();for(const j of parent)if(!used.has(j)){const g=parent.filter(h=>h===j||pair[j][h]>t);g.forEach(h=>used.add(h));children.push(g);}if(children.length>1)out.push({fork:t,parent,children});}}return out;}
function source(trial){const p=Q.source(trial,'A'),b=Books.load()[trial%9],r=E.rng('source','TB3',trial);
 for(let attempt=1;attempt<=100000;attempt++){
  const pt=p.pt.map(s=>s.slice()),edits=[];
  for(const f of forks()){const members=f.children[r.below(f.children.length)],at=f.fork+1,L=3,start=r.below(b.text.length-L+1),tokens=Array.from(b.text.slice(start,start+L),x=>b.alphabet.indexOf(x));for(const i of members)pt[i].splice(at,L,...tokens);edits.push({...f,members,at,L,start,tokens});}
  if(JSON.stringify(tree(pt))===JSON.stringify(R.PREFIX))return {...p,pt,edits,attempts:attempt};
 }throw Error('source cap');}
function packet(q){E.setFrameLength(q.h||4);const p=source(q.trial),base=TC.makeKey({m:16,level:3,c:.015673386,trial:q.trial},p.alphabet.length);let k=E.key(q.id,base,q.trial);if(q.control)k=E.shuffled(k,q.trial);
 const S=[],trace=[];for(const input of p.pt){const z=E.codec(k,input);R.eq(E.codec(k,z.out,true).out,input);S.push(z.out);trace.push({guards:z.guards});}
 R.eq(S.map(s=>s.length),R.LENGTHS);R.eq(tree(S),R.PREFIX);R.assert(S.every(s=>s.every((x,t)=>!t||x!==s[t-1])),'double');
 return {...q,S,pt:p.pt,key:k,values:{...Q.measure(S),...B.measure(S,{open:[24,24,24,5,9,5,20,20,20]},['C6'])},H:D.detect(S).canonical,trace,source_hash:sha(p.pt),key_hash:sha(k),book:p.book,language:q.trial%9<3?'en':'fi',edits:p.edits,structural_attempts:p.attempts,rejections:{opening_tree:p.attempts-1,doubles:0}};
}
function hand(){E.setFrameLength(4);const A=5,deck=E.ids(83),read=[0,1,2,3,4],F=E.ids(41),N=E.ids(42).map(x=>x+41),S=E.ids(83).map(p=>p<41?(p+7)%41:41+(p-41+11)%42),pairs=read.map(a=>[[a,(a+13)%41],[(a+2)%41,(a+25)%41]]),actions=read.map((a,i)=>{let U=S.slice();for(const [x,y] of pairs[i])[U[x],U[y]]=[U[y],U[x]];return U;}),base={deck,read,regionF:F,regionN:N,S,pairs,actions};
 const out={};for(const id of ['Q4','D4','TS4','HG4']){let k={id,deck,read,F,N,S,pairs,actions},input=[0,1,2,0,4,4,3,1,0,2,2,4];
 if(id==='Q4'){k.quarantine=[37,38,39,40];k.activeS=E.ids(83);k.actions=read.map(p=>{const U=E.ids(83),q=k.quarantine;U[p]=q[0];U[q[0]]=q[1];U[q[1]]=q[2];U[q[2]]=q[3];U[q[3]]=p;return U;});}
 if(id==='TS4')k.fast=read.map(a=>E.ids(83).map(p=>p<41?(p+a+1)%41:p));const z=E.codec(k,input,false,true);R.eq(E.codec(k,z.out,true).out,input);out[id]={key:k,input,output:z.out,guards:z.guards,states:z.states};}return out;}
function main(){const [mode,src,dst,deadline]=process.argv.slice(2);
 if(mode==='hand'){fs.writeFileSync(src,JSON.stringify(hand(),null,2)+'\n');return;}
 if(mode==='imports'){Books.load();fs.writeFileSync(src,JSON.stringify([...seen].sort(),null,2)+'\n');return;}
 const jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');for(let i=0;i<jobs.length;i++){R.assert(Date.now()/1000<+deadline,'deadline');fs.writeSync(fd,JSON.stringify(packet(jobs[i]))+'\n');if((i+1)%16===0)process.stderr.write(JSON.stringify({done:i+1,total:jobs.length})+'\n');}fs.closeSync(fd);fs.writeFileSync(dst+'.IO.json',JSON.stringify([...seen].sort(),null,2)+'\n');}
module.exports={packet,source,hand};if(require.main===module)main();
