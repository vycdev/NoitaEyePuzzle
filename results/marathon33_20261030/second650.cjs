'use strict';
// Independent face-location representation, separately expressed batch algebra.
function inverse(a){const z=Array(a.length);a.forEach((v,i)=>z[v]=i);return z;}
function codec(k,word,decode=false,start={}){
 let loc=inverse(k.L),r=start.q||0,clock=start.phase||0,history=Array(clock).fill(0),out=[];
 const invt=k.tapes.map(inverse);
 for(const value of word){
  const letters=[];
  for(let a=0;a<k.A;a++){
   let v=a;
   if(k.id==='R_BATCH_XOR'){
    if(r){if(a%2===0&&a+1<k.m)v=a+1;else if(a%2===1)v=a-1;}
   }else if(k.id!=='D_BATCH_SUM')v=(a+r)%k.m;
   letters.push(2*v+(clock&1));
  }
  const a=decode?letters.indexOf(loc[value]):value;
  if(a<0||a>=k.A)throw Error('unreadable');
  const label=loc.indexOf(letters[a]);out.push(decode?a:label);history.push(a);
  clock++;
  if(clock===4){
   if(k.id==='D_BATCH_SUM'){
    const h=(history[0]+history[1]+history[2]+history[3])%k.m;
    loc=loc.map(site=>invt[h][site]);
   }else if(k.id==='R_BATCH_XOR'){
    const bit=((history[0]&1)+(history[1]&1)+(history[2]&1)+(history[3]&1))%2;
    r=(r+bit)%2;
   }else{
    const h=k.id==='R_BATCH_MOMENT'?history[0]+2*history[1]+2*history[2]+history[3]:history[0]+history[1]+history[2]+history[3];
    r=(r+h)%k.m;
   }
   clock=0;history=[];
  }
 }
 return out;
}
module.exports={codec};
