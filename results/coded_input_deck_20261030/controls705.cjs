'use strict';
const fs=require('fs'),C=require('./coded705.cjs'),L=require('./locks685.cjs'),M=require('./machines685.cjs');
const eq=(x,y)=>{if(!C.same(x,y))throw Error('FAILED_CONTROL '+JSON.stringify([x,y]));};
function physical(k,seq,decode=false){const at=Array(k.deck.length);k.deck.forEach((card,p)=>at[card]=p);let out=[];for(const v of seq){const a=decode?k.read.findIndex(p=>at[v]===p):v;if(a<0)throw Error('decode');const card=at.indexOf(k.read[a]);out.push(decode?a:card);const inv=Array(k.deck.length);k.actions[a].forEach((p,x)=>inv[p]=x);for(let card=0;card<at.length;card++)at[card]=inv[at[card]];}return out;}
function codec(k,s,decode=false){let D=k.deck.slice(),out=[];for(const v of s){const a=decode?k.read.findIndex(x=>D[x]===v):v;out.push(decode?a:D[k.read[a]]);D=k.actions[a].map(p=>D[p]);}return out;}
function phase(H,w,lengths){let n=0;for(const h of H){if(h.end>lengths[h.i]||h.other_end>lengths[h.j]||h.offset!==h.other_start-h.start)throw Error('bad consumer range/offset');n+=h.offset%w!==0;}return n;}
let toy=[];for(const n of [7,11]){const k={deck:C.ids(n),read:[0,1],actions:[2,3].map(d=>C.ids(n).map(x=>(x+d)%n))};let chars=0;for(const s of L.words(2,8)){const out=codec(k,s);eq(out,physical(k,s));eq(codec(k,out,true),s);eq(physical(k,out,true),s);chars+=s.length;}const block=L.partitionLock(k.actions,n),periodic=L.periodicLock({n,A:2},(_,s)=>codec(k,s));if(block.locked||periodic.locked)throw Error('FAILED_CONTROL prime lock');toy.push({n,words:511,chars,block,periodic});}
const H=[0,2,3,-1,4].map((offset,j)=>({i:0,j:1,start:10+j*2,end:11+j*2,other_start:10+j*2+offset,other_end:11+j*2+offset,offset}));eq(phase(H,2,[100,100]),2);let faults=[];
const wrongPhase=H.map(h=>({...h,offset:0,other_start:h.start,other_end:h.end}));faults.push({id:'wrong_phase',observed:phase(wrongPhase,2,[100,100]),expected:2,rejected:phase(wrongPhase,2,[100,100])!==2});
faults.push({id:'wrong_width',observed:phase(H,3,[100,100]),expected:2,rejected:phase(H,3,[100,100])!==2});
let reject=false;try{phase([{...H[0],end:101}],2,[100,100]);}catch(e){reject=true;}faults.push({id:'cross_body_join',rejected:reject});if(!faults.every(x=>x.rejected))throw Error('FAILED_CONTROL faulty consumer');
const cf=C.code('P3','en',705000101),letters=[0,1,2,3,4,5],digits=C.encode(cf,letters);eq(C.decode(cf,digits).letters,letters);const cut=digits.slice(0,-1);eq(C.recode(cf,C.decode(cf,cut)),cut);
const manual={deck:C.ids(7),read:[0,1],actions:[C.ids(7).map(x=>(x+2)%7),C.ids(7).map(x=>(x+3)%7)]};
// Hand trace: output0, then action+2; next reader1 emits3; +3;
// next reader0 emits5; +2; next reader1 emits1.
eq(codec(manual,[0,1,0,1]),[0,3,5,1]);
const pref=[0,0,0],fork=[0,1,0];const a=codec(manual,pref),b=codec(manual,fork);eq(a,[0,2,4]);eq(b,[0,3,5]);
const fw=[[0,0],[0,1],[1,0],[1,1]],lp=[[0,2],[1,2]],dp=lp.map(s=>s.flatMap(a=>fw[a])),cp=dp.map(s=>codec(manual,s));eq(cp,[[0,2,5,0],[0,3,6,1]]);dp.forEach((s,i)=>{eq(physical(manual,cp[i],true),s);eq(s.reduce((v,d,j)=>j%2?v.slice(0,-1).concat(v.at(-1)+d):v.concat(2*d),[]),lp[i]);});
fs.writeFileSync(__dirname+'/MECHANICAL_CONTROLS.json',JSON.stringify({status:'PASS',prime_lock_only:toy,hand_encode:[0,3,5,1],code_roundtrip:true,terminal_prefix_roundtrip:true,inside_codeword_digit_fork:{letters:lp,digits:dp,outputs:cp,fork_tick:1,width:2},toy_off_phase_count:2,faulty_consumers:faults},null,2)+'\n');
module.exports={physical,codec,phase};
