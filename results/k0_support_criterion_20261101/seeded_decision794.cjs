'use strict';
// Executable exact finite procedure, intentionally NOT a new rejection campaign.
// Output intervals / unfinished ranges never become zero or impossibility.
const crypto=require('crypto');
const MOD=0x100000000,C=0x6D2B79F5;
function seedForTrial(trial){return crypto.createHash('sha256').update(JSON.stringify([271000000,'core8',trial])).digest().readUInt32LE(0);}
function stream(initial){
 let s=initial|0;
 return {below(n){s=s+C|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return Math.floor(((t^t>>>14)>>>0)/MOD*n);},state(){return s>>>0;}};
}
function proposal(k,rng,letter,mode){
 const size=k.S.length,W=mode==='plain'?Array.from({length:size},(_,i)=>i):k.WF.concat(k.WN),
       F=mode==='plain'?k.regionF:k.WF,N=mode==='plain'?k.regionN:k.WN,
       T=Array.from({length:size},(_,i)=>i),tape=[];
 for(let j=0;j<8;j++){
  const x=W[rng.below(W.length)],cross=rng.below(1e9)/1e9<.015673386,
        pool=F.includes(x)?(cross?N:F):(cross?F:N),ys=pool.filter(y=>y!==x),
        y=ys[rng.below(ys.length)];
  if(!Number.isInteger(x)||!Number.isInteger(y)||x===y)return {legal:false,accepted:false,state:rng.state(),tape};
  [T[x],T[y]]=[T[y],T[x]];tape.push([x,y]);
 }
 const U=T.map(p=>k.S[p]),accepted=k.read.every(p=>U[p]!==k.read[letter]);
 return {legal:true,accepted,state:rng.state(),tape,U};
}
function decideState(k,initial,{mode='restricted',cap=100000,proposalBudget=Infinity}={}){
 const rng=stream(initial),witness=[],attempts=[];let used=0;
 for(let letter=0;letter<k.read.length;letter++){
  let success=false;
  for(let i=1;i<=cap;i++){
   if(used>=proposalBudget)return {status:'UNRESOLVED_BUDGET',initial,used,letter};
   const p=proposal(k,rng,letter,mode);used++;
   if(!p.legal)return {status:'MALFORMED_GENERATOR',initial,used,letter};
   if(p.accepted){witness.push(p.tape);attempts.push(i);success=true;break;}
  }
  if(!success)return {status:'CAP_FAILURE_NOT_STRUCTURAL_PROOF',initial,used,letter};
 }
 return {status:'SUCCESS_FOR_THIS_STATE',initial,used,tapes:witness,attempts};
}
function enumerateStates(k,{first=0,last=MOD,mode='restricted',maxStates=0,maxProposals=0}={}){
 if(!Number.isInteger(first)||!Number.isInteger(last)||first<0||last>MOD||first>last)throw Error('bad state range');
 let tested=0,successful=0,used=0;const states=[];
 for(let s=first;s<last;s++){
  if(tested>=maxStates||used>=maxProposals)return {status:'UNRESOLVED_BUDGET',first,last,tested,successful,used,states};
  const r=decideState(k,s,{mode,proposalBudget:maxProposals-used});used+=r.used;
  if(r.status==='UNRESOLVED_BUDGET'||r.status==='MALFORMED_GENERATOR')return {status:r.status,first,last,tested,successful,used,states};
  tested++;if(r.status==='SUCCESS_FOR_THIS_STATE'){successful++;states.push(s);}
 }
 return {status:first===0&&last===MOD?'EXHAUSTED_ALL_UINT32_STATES':'EXHAUSTED_DECLARED_SUBRANGE',first,last,tested,successful,used,states};
}
module.exports={seedForTrial,stream,proposal,decideState,enumerateStates};
if(require.main===module)throw Error('Library only. No automatic rejection campaign or state census is authorized by this entry.');
