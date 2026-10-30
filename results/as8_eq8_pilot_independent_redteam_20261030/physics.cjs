'use strict';
// Independent pull-deck and inverse-location physical implementations.
const ids=n=>Array.from({length:n},(_,i)=>i);
function action(k,arm,a,h){
 let ix=a;
 if(arm==='AS8')ix=(a+h.reduce((x,y)=>x+y,0))%k.read.length;
 if(arm==='EQ8' && h.length){let d=0;for(let i=h.length-2;i>=0;i--)if(h[i]===h[h.length-1]){d=h.length-1-i;break;}ix=(a+d)%k.read.length;}
 let p=k.actions[ix].slice();
 if(arm==='AS8'||arm==='EQ8'){
  const image=k.read.map(x=>p[x]),q=p.indexOf(k.read[a]);
  if(k.read.includes(q)){const spare=ids(p.length).find(x=>!image.includes(x));const j=p.indexOf(spare);p[q]=spare;p[j]=k.read[a];}
 }
 return p;
}
function reader(k,arm,h){let out=k.read.slice();if(arm==='LF4'){const g=h.reduce((a,b)=>a+b,0)%out.length;out=out.map((_,a)=>k.read[(g-a+out.length)%out.length]);}return out;}
function pull(k,arm,seq,dec=false){let D=k.deck.slice(),h=[],last=-1,outputs=[],trace=[];for(const x of seq){let R=reader(k,arm,h),P=D.slice();if(arm==='LF4'){let pos=P.indexOf(last);if(R.includes(pos)){let spare=ids(D.length).find(i=>!R.includes(i));[P[pos],P[spare]]=[P[spare],P[pos]];}}
 let a=dec?R.findIndex(p=>P[p]===x):x;if(a<0||a>=R.length)throw Error('invalid');let c=P[R[a]];if(c===last)throw Error('double');outputs.push(dec?a:c);let U=action(k,arm,a,h);D=U.map(p=>D[p]);h=h.concat(a).slice(-(arm==='LF4'?3:8));last=c;trace.push({D:D.slice(),h:h.slice()});}return {outputs,trace};}
function inverse(k,arm,seq,dec=false){let loc=ids(k.deck.length);k.deck.forEach((face,p)=>loc[face]=p);let h=[],last=-1,outputs=[],trace=[];for(const x of seq){let R=k.read.map((_,i)=>arm==='LF4'?k.read[((h.reduce((s,x)=>s+x,0)-i)%k.read.length+k.read.length)%k.read.length]:k.read[i]),v=loc.slice();if(arm==='LF4'&&last>=0&&R.includes(v[last])){let spare=ids(v.length).find(i=>!R.includes(i)),f=v.indexOf(spare);[v[last],v[f]]=[v[f],v[last]];}
 let a=dec?R.indexOf(v[x]):x;if(a<0||a>=R.length)throw Error('invalid');let c=v.indexOf(R[a]);if(c===last)throw Error('double');outputs.push(dec?a:c);let idx=a, A=k.read.length;if(arm==='AS8'){for(const t of h)idx+=t;idx%=A;}if(arm==='EQ8'&&h.length){for(let d=1;d<h.length;d++)if(h[h.length-1-d]===h[h.length-1]){idx=(a+d)%A;break;}}let U=k.actions[idx],inv=ids(U.length);U.forEach((old,newp)=>inv[old]=newp);if(arm==='AS8'||arm==='EQ8'){let dest=inv[k.read[a]];if(k.read.includes(dest)){let image=new Set(k.read.map(p=>U[p]));let spare=ids(U.length).find(p=>!image.has(p));let other=inv[spare];inv[k.read[a]]=other;inv[spare]=dest;}}loc=loc.map(p=>inv[p]);h=[...h,a].slice(-(arm==='LF4'?3:8));last=c;let D=ids(loc.length);loc.forEach((p,f)=>D[p]=f);trace.push({D,h:h.slice()});}return {outputs,trace};}
module.exports={action,reader,pull,inverse};
