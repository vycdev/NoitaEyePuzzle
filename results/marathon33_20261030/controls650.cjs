'use strict';
const fs=require('fs'),M=require('./machines650.cjs'),Second=require('./second650.cjs');
const P=JSON.parse(fs.readFileSync(__dirname+'/PROTOCOL.json')),A=P.arms;
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function words(n){return Array.from({length:2**n},(_,k)=>Array.from({length:n},(_,j)=>(k>>j)&1));}
function badmap(x,y){let f=new Map(),g=new Map();for(let t=0;t<x.length;t++){
 if(f.has(x[t])&&f.get(x[t])!==y[t]||g.has(y[t])&&g.get(y[t])!==x[t])return {tick:t,left:x[t],right:y[t],prior_right:f.get(x[t]),prior_left:g.get(y[t])};
 f.set(x[t],y[t]);g.set(y[t],x[t]);}return null;}
function mask(x,y){return x.map((v,i)=>v===y[i]?'1':'0').join('');}
const target='1'.repeat(24)+'0'.repeat(4)+'1'.repeat(4)+'0'.repeat(4)+'1'.repeat(13);
function main(){
 const result={status:'PASS',arms:{},scope:'Declared seeded public tapes, all words/states/phases as specified; not all N! keys. Structural proofs cover the admitted tape family.',mutations:[]};
 for(const id of A){let r={codec_words:0,codec_characters:0,doubles:0,second_mismatches:0,decode_mismatches:0,same_phase_cases:0,same_phase_violations:0,cross_phase_cases:0,cross_phase_violations:0,toys:[],conditional_mask:[],native_witness:null};
  for(const n of [7,8,9]){
   const k=M.key(id,n,2),m=k.m,qstates=id==='D_BATCH_SUM'?[0]:M.ids(id==='R_BATCH_XOR'?2:m);
   for(let length=0;length<=9;length++)for(const w of words(length))for(let phase=0;phase<4;phase++)for(const q of qstates){
    const start={phase,q},s=M.codec(k,w,false,start).out;
    r.codec_words++;r.codec_characters+=w.length;r.doubles+=s.slice(1).filter((v,i)=>v===s[i]).length;
    r.second_mismatches+=!eq(Second.codec(k,w,false,start),s);r.decode_mismatches+=!eq(Second.codec(k,s,true,start),w)||!eq(M.codec(k,s,true,start).out,w);
   }
   let ss=0,sv=0,cc=0,cv=0,witness=null;
   for(const w of words(9))for(let p=0;p<4;p++)for(let v=0;v<4;v++){
    const states=id==='D_BATCH_SUM'?words(2):qstates;
    for(const u of states)for(const z of states){
     let x,y;
     if(id==='D_BATCH_SUM'){
      x=M.codec(k,u.concat(w),false,{phase:p}).out.slice(6);y=M.codec(k,z.concat(w),false,{phase:v}).out.slice(6);
     }else{x=M.codec(k,w,false,{phase:p,q:u}).out.slice(4);y=M.codec(k,w,false,{phase:v,q:z}).out.slice(4);}
     const b=badmap(x,y);
     if(p===v){ss++;sv+=!!b;}else{cc++;cv+=!!b;if(b&&!witness)witness={word:w,phases:[p,v],starts:[u,z],after_settling_outputs:[x,y],contradiction:b};}
    }
   }
   r.same_phase_cases+=ss;r.same_phase_violations+=sv;r.cross_phase_cases+=cc;r.cross_phase_violations+=cv;
   r.toys.push({N:n,same_phase_cases:ss,same_phase_violations:sv,cross_phase_cases:cc,cross_phase_violations:cv,witness});
   let count=0,total=0;const prefix=Array.from({length:24},(_,j)=>j%2),tail=Array.from({length:13},(_,j)=>j%2);
   for(const u of words(4))for(const v of words(4))for(const mid of words(4)){
    const left=prefix.concat(u,mid,v,tail),right=prefix.concat(u.map(x=>1-x),mid,v.map(x=>1-x),tail);
    count+=mask(M.codec(k,left).out,M.codec(k,right).out)===target;total++;
   }
   const u=[0,1,0,1],v=u.map(x=>1-x),left=prefix.concat(u,[0,0,1,1],u,tail),right=prefix.concat(v,[0,0,1,1],v,tail);
   if(mask(M.codec(k,left).out,M.codec(k,right).out)!==target)throw Error('conditional reachability failure');
   r.conditional_mask.push({N:n,source_law:'Shared alternating24, independent uniform binary4 left block and complement right, shared uniform binary4, another independent uniform4/complement fork, shared alternating13.',exact_mask_numerator:count,exact_mask_denominator:total,constructed_0101_1010_probability:1,source_law_is_not_TB3:true});
  }
  // Recurrent native counterexample: periodic input, compare phase0 and phase2.
  const k=M.key(id,83,30),cycles=[];
  for(let ell=1;ell<=6&&!r.native_witness;ell++)for(const w of words(ell)){
   const seq=Array.from({length:2000},(_,i)=>w[i%ell]),x=M.codec(k,seq,false,{phase:0}).out,y=M.codec(k,seq,false,{phase:2}).out;
   const b=badmap(x.slice(256),y.slice(256));if(b)r.native_witness={period:w,phases:[0,2],discarded:256,checked:1744,contradiction:b,second_match:eq(Second.codec(k,seq,false,{phase:0}),x)&&eq(Second.codec(k,seq,false,{phase:2}),y)};
  }
  if(r.doubles||r.second_mismatches||r.decode_mismatches||r.same_phase_violations)throw Error('binding mechanical control '+id+JSON.stringify(r));
  result.arms[id]=r;
 }
 // A tick-commit mutation differs from the batch machine on this fixed word.
 const k=M.key('R_BATCH_SUM',9,2),w=[1,0,1,1,0,1,0,0],right=M.codec(k,w).out;let q=0;
 const wrong=w.map((a,t)=>{const c=2*((a+q)%4)+t%2;q=(q+a)%4;return c;});
 if(eq(right,wrong))throw Error('uncaught commit mutation');result.mutations.push('commit-every-tick mutant rejected');
 fs.writeFileSync(__dirname+'/MECHANICAL_CONTROLS.json',JSON.stringify(result,null,2)+'\n');
}
if(require.main===module)main();module.exports={badmap,mask,target};
