'use strict';
// Ciphertext-only serial exporter and statistic. No source/answer or Eye IO.
const crypto=require('crypto'),fs=require('fs');
const OPEN=[24,24,24,5,9,5,20,20,20],LEN=[98,102,117,101,136,123,118,119,113];
function exportPacket(p){
 if(!p||p.S?.length!==9||p.S.some((s,i)=>s.length!==LEN[i]||s.some((x,t)=>!Number.isInteger(x)||x<0||x>=83||(t&&x===s[t-1]))))throw Error('INVALID_EXPORT');
 return {id:String(p.id),S:p.S};
}
function rng(tag){let s=crypto.createHash('sha256').update(JSON.stringify([541000000,tag])).digest().readUInt32LE(0);return n=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return Math.floor(((t^t>>>14)>>>0)/4294967296*n);};}
function shuffle(S,id,rep){
 const r=rng([id,rep]);return S.map((s,i)=>{for(let attempt=0;attempt<10000;attempt++){let a=s.slice();for(let t=a.length-1;t>OPEN[i]+1;t--){const j=OPEN[i]+1+r(t-OPEN[i]);[a[t],a[j]]=[a[j],a[t]];}if(a.every((x,t)=>!t||x!==a[t-1]))return a;}throw Error('NULL_CAP');});
}
function windows(S){
 const out=[];let crossOpp=0,sameOpp=0;
 for(let i=0;i<9;i++)for(let j=i;j<9;j++){
  const a=S[i],b=S[j];
  for(let delta=i===j?1:1-a.length;delta<b.length;delta++){
   const begin=Math.max(OPEN[i]+1,OPEN[j]+1-delta),end=Math.min(a.length,b.length-delta);
   if(end-begin<24)continue;
   if(i===j)sameOpp+=end-begin;else crossOpp+=end-begin;
   const f=new Int16Array(83).fill(-1),g=new Int16Array(83).fill(-1),m=new Int16Array(83);
   let right=begin,prev=-1,kinds=0,equal=0;
   for(let left=begin;left<end;left++){
    for(;right<end;right++){
     const x=a[right],y=b[right+delta];if((f[x]>=0&&f[x]!==y)||(g[y]>=0&&g[y]!==x))break;
     if(!m[x]){f[x]=y;g[y]=x;kinds++;}m[x]++;if(x===y)equal++;
    }
    const L=right-left;
    if(right!==prev){if(L>=24&&L-kinds>=3&&equal*4<=L)out.push({i,j,a:left,b:left+delta,L,s:L-kinds});prev=right;}
    const x=a[left],y=b[left+delta];if(!--m[x]){f[x]=-1;g[y]=-1;kinds--;}if(x===y)equal--;
   }
  }
 }
 return {H:out,ratio:crossOpp/sameOpp,crossOpp,sameOpp};
}
function base(S){
 const z=windows(S),cross=z.H.filter(h=>h.i!==h.j),same=z.H.filter(h=>h.i===h.j);
 const top=(hs,k)=>hs.map(h=>h.L*h.s).sort((a,b)=>b-a).slice(0,k).reduce((a,b)=>a+b,0);
 const cov=pred=>{const m=LEN.map(n=>new Uint8Array(n));for(const h of cross)if(pred(h))for(let t=0;t<h.L;t++){m[h.i][h.a+t]=1;m[h.j][h.b+t]=1;}return m.reduce((n,a)=>n+a.reduce((s,x)=>s+x,0),0);};
 const c24=cov(()=>true),c40=cov(h=>h.L>=40);
 return [cov(h=>h.L*h.s>=97),cov(h=>h.L*h.s>=300),cov(h=>h.L>=32&&h.L*h.s>=97),top(cross,1),top(cross,8),top(cross,8)-z.ratio*top(same,8),c40/Math.max(1,c24),c40-.5*cov(h=>h.L<32)];
}
const names=['legacy97','coverage300','coverage32','top1','top8','top8_z','cross_same','long_fraction','long_short','top8_z_contrast'];
function combine(b,ns){
 const zs=k=>{const a=ns.map(s=>s[k]),mean=a.reduce((s,x)=>s+x,0)/a.length,sd=Math.sqrt(a.reduce((s,x)=>s+(x-mean)**2,0)/(a.length-1));return (b[k]-mean)/Math.max(1,sd);};
 return Object.fromEntries(names.map((name,i)=>[name,[b[0],b[1],b[2],b[3],b[4],zs(4),b[5],b[6],b[7],zs(5)][i]]));
}
function measure(p){const e=exportPacket(p),b=base(e.S),ns=Array.from({length:16},(_,rep)=>base(shuffle(e.S,e.id,rep)));return {id:e.id,base:b,shuffle_bases:ns,scores:combine(b,ns)};}
module.exports={OPEN,LEN,exportPacket,rng,shuffle,windows,base,names,combine,measure};
if(require.main===module){const [src,dst,deadline]=process.argv.slice(2),ps=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');let n=0;for(const p of ps){if(Date.now()/1000>+deadline)throw Error('DEADLINE');fs.writeSync(fd,JSON.stringify(measure(p))+'\n');if(++n%8===0)process.stderr.write(JSON.stringify({measured:n,total:ps.length})+'\n');}fs.closeSync(fd);}
