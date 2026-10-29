'use strict';
// Inverse-location physical implementation. It imports no historical encoder.
const fs=require('fs'),readline=require('readline'),crypto=require('crypto');
const seq=n=>Array.from({length:n},(_,i)=>i);
function random(...tags){let s=crypto.createHash('sha256').update(JSON.stringify([271000000,...tags])).digest().readUInt32LE(0);return n=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return Math.floor(((t^t>>>14)>>>0)/4294967296*n);};}
function permute(a,r){let b=a.slice();for(let i=b.length-1;i>0;i--){let j=r(i+1);[b[i],b[j]]=[b[j],b[i]];}return b;}
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function physical(k,plain,cipher){const A=k.read.length,N=k.deck.length,read=k.read,spare=seq(N).find(p=>!read.includes(p));let loc=Array(N);k.deck.forEach((v,p)=>loc[v]=p);let h=k.id==='SR12'?Array(k.H).fill(A):k.id==='LF4'?Array(3).fill(0):[],last=-1,guards=0,states=[],cache=new Map();
 const invActions=k.actions.map(act=>{let inv=Array(N);act.forEach((old,p)=>inv[old]=p);return inv;});
 function chart(tag){let code=JSON.stringify(tag);if(cache.has(code))return cache.get(code);let r=random('chart',k.id,k.trial,tag),p=seq(N);for(const pool of [k.regionF,k.regionN]){let z=permute(pool,r);pool.forEach((x,i)=>p[x]=z[i]);}cache.set(code,p);return p;}
 for(let t=0;t<plain.length;t++){
  let a=plain[t],P=Array(N),D=Array(N);loc.forEach((p,face)=>D[p]=face);
  if(k.id==='TB3')P=D.slice();
  else if(k.id==='LF4'){let g=h.reduce((x,y)=>x+y,0),Q=seq(N);for(let c=0;c<A;c++)Q[read[c]]=read[((g-c)%A+A)%A];for(let p=0;p<N;p++)P[p]=D[Q[p]];}
  else if(k.id==='FA16'){let alpha=1,beta=0;for(const x of h){beta=(alpha*k.beta[x]+beta)%83;alpha=alpha*k.alpha[x]%83;}for(let p=0;p<N;p++)P[p]=k.deck[(alpha*p+beta)%83];}
  else if(k.id==='SR12'){let tag=h.reduce((s,x,i)=>(s+(2**i)*x)%83,0),C=chart(tag);for(let p=0;p<N;p++)P[p]=k.deck[C[p]];}
  else throw Error('unknown arm');
  const provisional=P.slice(),pos=P.indexOf(last),guard=read.includes(pos);if(guard){[P[pos],P[spare]]=[P[spare],P[pos]];guards++;}
  const c=P[read[a]], decoded=read.findIndex(p=>P[p]===cipher[t]);if(c!==cipher[t]||decoded!==a||c===last)throw Error(`physical mismatch ${k.id} ${t}`);
  states.push({loc:loc.slice(),h:h.slice(),last,provisional,guard,plain:a,out:c});
  last=c;if(k.id==='TB3'||k.id==='LF4')loc=loc.map(p=>invActions[a][p]);
  if(k.id==='LF4')h=h.slice(1).concat(a);else if(k.id==='FA16'||k.id==='SR12')h=h.concat(a).slice(-k.H);
 }
 return {states,guards};
}
function audit(packet, fixed){let states=packet.pt.map((p,i)=>{let x=physical(packet.key,p,packet.S[i]);if(x.guards!==packet.guards[i])throw Error('guard count');return x.states;}),w=[];
 for(let i=0;i<9;i++)for(let j=i+1;j<9;j++){
  let a=packet.S[i],b=packet.S[j],n=Math.min(a.length,b.length),d=0;while(d<n&&a[d]===b[d])d++;if(!d||d===n)continue;
  let mask=d+24<n&&Array.from({length:25},(_,k)=>a[d+k]===b[d+k]).every((x,k)=>x===(k>=4&&k<8||k>=12));
  let end=Math.min(n,d+65),runs=[];for(let t=d+1;t<end;){if(a[t]!==b[t]){t++;continue;}let s=t++;while(t<end&&a[t]===b[t])t++;if(t-s>=13)runs.push([s,t]);}
  if(mask||runs.length||(fixed&&i===0&&j===1)){
   let spans=(mask?[[d,d+25,'mask']]:[]).concat(runs.map(([s,e])=>[s,e,'run'])).map(([s,e,kind])=>{let a0=states[i][s],b0=states[j][s],flags=[];for(let t=s;t<e;t++){let x=states[i][t],y=states[j][t];flags.push({t,output:x.out===y.out,plaintext:x.plain===y.plain,plain_pair:[x.plain,y.plain],outputs:[x.out,y.out],previous:[x.last,y.last],guards:[x.guard,y.guard],history_equal:same(x.h,y.h),deck_equal:same(x.loc,y.loc),provisional:same(x.provisional,y.provisional),retained:same(x.loc,y.loc)&&same(x.h,y.h)&&x.last===y.last});}return {kind,start:s,end:e,output_all:flags.every(x=>x.output),plaintext_all:flags.every(x=>x.plaintext),provisional_at_onset:flags[0].provisional,retained_at_onset:flags[0].retained,retained_any:flags.some(x=>x.retained),ticks:flags,guards:states[i].slice(s,e).filter(x=>x.guard).length+states[j].slice(s,e).filter(x=>x.guard).length};});
   w.push({i,j,d,mask,runs:spans,fixed:!!(fixed&&i===0&&j===1)});
  }
 }
 return {trial:packet.trial,cell:packet.cell,id:packet.id,characters:packet.pt.reduce((s,x)=>s+x.length,0),witnesses:w};
}
let [infile,outfile,firstEN,firstFI]=process.argv.slice(2);let fd=fs.openSync(outfile,'wx'),count=0;
(async()=>{for await(const line of readline.createInterface({input:fs.createReadStream(infile),crlfDelay:Infinity})){if(!line)continue;let p=JSON.parse(line),x=audit(p,p.trial===+firstEN||p.trial===+firstFI);fs.writeSync(fd,JSON.stringify(x)+'\n');count++;}fs.closeSync(fd);process.stderr.write(`physical packets ${count}\n`);})().catch(e=>{console.error(e);process.exitCode=1;});
