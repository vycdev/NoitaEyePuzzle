'use strict';
// Task-owned physical laws and canonical aligned-isomorph discovery.
const ids=n=>Array.from({length:n},(_,i)=>i);
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function memory(k,h){return k.id==='EDGE_FOLD'&&k.A>=4?(2*h)%(2*k.A-7):h;}
function codec(k,w,decode=false,fault=null){
 let q=0,h=0,D=k.deck.slice(),last=-1,out=[],guards=0,selected=0;
 for(const value of w){
  let bank;
  if(k.id.startsWith('EDGE_')){
   bank=ids(k.A).map(a=>D[(q+a)%k.n]);
   const a=decode?bank.indexOf(value):value;if(a<0||a>=k.A)throw Error('illegal input');
   const f=fault==='fold_modulus'&&k.id==='EDGE_FOLD'?(2*h)%(2*k.A-5):memory(k,h);
   if(fault==='update_timing'){h=a;q=(q+a+(k.id==='EDGE_FOLD'?(2*h)%(2*k.A-7):h)+1)%k.n;out.push(decode?a:D[(q+a)%k.n]);}
   else{out.push(decode?a:bank[a]);q=(q+a+f+1)%k.n;h=a;}
  }else{
   bank=k.read.map(p=>D[p]);const j=bank.indexOf(last);
   if(j>=0){bank[j]=D[k.spare];guards++;}
   const a=decode?bank.indexOf(value):value;if(a<0||a>=k.read.length)throw Error('illegal K0');
   const c=bank[a];out.push(decode?a:c);selected+=+(j===a);last=c;D=k.actions[a].map(x=>D[x]);
  }
 }
 return {out,guards,selected_guards:selected};
}
function lcp(a,b){let d=0;while(d<Math.min(a.length,b.length)&&a[d]===b[d])d++;return d;}
function discover(S){
 const cuts=S.map((s,i)=>Math.max(0,...S.slice(0,i).map(t=>lcp(s,t)))),H=[];
 for(let i=0;i<S.length;i++)for(let j=i+1;j<S.length;j++){
  const a=S[i],b=S[j];
  for(let off=1-a.length;off<b.length;off++){
   const lo=Math.max(0,-off,cuts[i],cuts[j]-off),hi=Math.min(a.length,b.length-off);if(hi-lo<24)continue;
   let r=lo,prior=-1,distinct=0,eq=0;const f=new Int16Array(83).fill(-1),rev=new Int16Array(83).fill(-1),cnt=new Int16Array(83);
   for(let left=lo;left<hi;left++){
    while(r<hi){let x=a[r],y=b[r+off];if((f[x]>=0&&f[x]!==y)||(rev[y]>=0&&rev[y]!==x))break;if(!cnt[x]){f[x]=y;rev[y]=x;distinct++;}cnt[x]++;eq+=+(x===y);r++;}
    const length=r-left;
    if(r!==prior&&length>=24&&eq*4<=length&&length-distinct>=3){
     const arrows=[];for(let x=0;x<83;x++)if(f[x]>=0)arrows.push([x,f[x]]);
     H.push({i,j,start:left,end:r,other_start:left+off,other_end:r+off,offset:off,length,strength:length-distinct,distinct,literal_equalities:eq,arrows});
    }
    prior=r;let x=a[left],y=b[left+off];eq-=+(x===y);if(!--cnt[x]){f[x]=-1;rev[y]=-1;distinct--;}
   }
  }
 }
 return H;
}
module.exports={codec,memory,lcp,discover,ids,same};
