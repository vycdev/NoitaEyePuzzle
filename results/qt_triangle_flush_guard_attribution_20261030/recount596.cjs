'use strict';
// Original-coordinate censored version of the disclosed step582 passage detector.
const fs=require('fs'),readline=require('readline'),crypto=require('crypto');
const detector=require('/Users/vycdev/code/NoitaEyePuzzle/results/marathon31_delayed_commit_20261030/detector.cjs');
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
function trace(k,seq){let D=k.deck.slice(),q=Array(k.d).fill(-1),hist=[],last=-1,out=[],T=[];let A=k.read.length;
 for(let a of seq){let shift=k.kind==='K0'?0:k.kind==='LF4'?hist.reduce((s,x)=>s+x,0):q.reduce((s,x)=>s+(x<0?0:x+1),0);
  let sites=Array.from({length:A},(_,j)=>k.kind==='RAIL'?2*((j+shift)%Math.floor(D.length/2)):k.read[((k.kind==='LF4'?shift-j:shift+j)%A+A)%A]);
  let p=D.indexOf(last), eff=sites.map(x=>k.guard&&x===p?k.spare:x), c=D[eff[a]];T.push({D:D.slice(),q:q.slice(),p,sites,eff,a,c});out.push(c);
  let old=k.kind==='K0'||k.kind==='LF4'?a:q.shift(), U=old<0?k.S:k.actions[old];D=U.map(x=>D[x]);if(k.d)q.push(a);if(k.kind==='LF4')hist=hist.concat(a).slice(-3);last=c;
 }return {out,T};}
function equal(a,b){return JSON.stringify(a)===JSON.stringify(b)}
function calcMask(pt,T,k,i,j,dlt,stats){let a=pt[i],b=pt[j], lo=Math.max(0,-dlt),end=Math.min(a.length,b.length-dlt),F=new Uint8Array(a.length),G=new Uint8Array(a.length),Sel=new Uint8Array(a.length),Un=new Uint8Array(a.length);
 if(k.kind==='K0')return {F,G,Sel,Un};
 Un.fill(1,lo,end);if(k.kind==='LF4')return {F,G,Sel,Un};
 let x=lo;
 while(x<end){if(a[x]!==b[x+dlt]){x++;continue;}let y=x+1;while(y<end&&a[y]===b[y+dlt])y++;
  for(let t=x;t<Math.min(y,x+k.d);t++){F[t]=Un[t]=1;if(equal(T[i][t].q,T[j][t+dlt].q))stats.early++;}
  let sigma=null;
  for(let t=x+k.d;t<y;t++){Un[t]=0;let l=T[i][t],r=T[j][t+dlt];if(!equal(l.q,r.q)||!equal(l.sites,r.sites))throw Error('queue or site covariance');
   if(!sigma){sigma=Array(l.D.length);for(let z=0;z<l.D.length;z++)sigma[l.D[z]]=r.D[z];}
   for(let z=0;z<l.D.length;z++)if(sigma[l.D[z]]!==r.D[z])throw Error('map changed');
   let bank=l.eff.some((v,z)=>sigma[l.D[v]]!==r.D[r.eff[z]]), selected=sigma[l.c]!==r.c;
   let cond=!!k.guard && !(l.p===r.p||(!l.sites.includes(l.p)&&!l.sites.includes(r.p)));
   if(bank!==cond||selected!==(l.eff[l.a]!==r.eff[r.a]))throw Error('guard certificate');
   if(bank)G[t]=1;if(selected)Sel[t]=1;
  }x=y;
 }return {F,G,Sel,Un};}
function cuts(S){return S.map((s,i)=>S.slice(0,i).reduce((m,t)=>{let n=0;while(n<Math.min(s.length,t.length)&&s[n]===t[n])n++;return Math.max(m,n)},0));}
function detectMasked(S,cache,mode){let result=[],cs=cuts(S);
 for(let i=0;i<S.length;i++)for(let j=i+1;j<S.length;j++){let a=S[i],b=S[j];
  for(let d=1-a.length;d<b.length;d++){let begin=Math.max(cs[i],cs[j]-d,0,-d),end=Math.min(a.length,b.length-d);if(end-begin<24)continue;
   let m=cache.get(`${i},${j},${d}`), masked=x=>mode==='F'?m.F[x]:mode==='G'?m.G[x]:(m.F[x]||m.G[x]);
   // Process disjoint contiguous allowed intervals; no concatenation of gaps.
   let seg=begin;
   while(seg<end){while(seg<end&&masked(seg))seg++;let stop=seg;while(stop<end&&!masked(stop))stop++;
    if(stop-seg>=24){let f=Array(83).fill(-1),g=Array(83).fill(-1),cnt=Array(83).fill(0),right=seg,prev=-1,kinds=0,eq=0;
     for(let left=seg;left<stop;left++){
      for(;right<stop;right++){let x=a[right],y=b[right+d];if((f[x]!==-1&&f[x]!==y)||(g[y]!==-1&&g[y]!==x))break;if(!cnt[x]){f[x]=y;g[y]=x;kinds++}cnt[x]++;if(x===y)eq++;}
      let n=right-left;if(right!==prev){if(n>=24&&eq*4<=n&&n-kinds>=3){let arrows=[];for(let z=0;z<83;z++)if(f[z]!==-1)arrows.push([z,f[z]]);result.push({i,j,start:left,end:right,other_start:left+d,other_end:right+d,offset:d,length:n,strength:n-kinds,distinct:kinds,literal_equalities:eq,arrows});}prev=right;}
      let x=a[left],y=b[left+d];if(--cnt[x]===0){f[x]=-1;g[y]=-1;kinds--}if(x===y)eq--;
     }
    }seg=stop+1;
   }
  }
 }return result;}
function work(p,k0){if(sha(p.pt)!==p.source_hash||sha(p.key)!==p.key_hash)throw Error('hash');let T=p.pt.map((x,i)=>{let z=trace(p.key,x);if(!equal(z.out,p.S[i]))throw Error('ciphertext');return z.T});
 let canonical=detector.detect(p.S).H;if(!equal(canonical,p.H))throw Error('passage mismatch');
 let cache=new Map(),stats={early:0,F:0,G:0,selected:0,unclassified:0};
 for(let i=0;i<p.pt.length;i++)for(let j=i+1;j<p.pt.length;j++)for(let d=1-p.pt[i].length;d<p.pt[j].length;d++){
  let m=calcMask(p.pt,T,p.key,i,j,d,stats);cache.set(`${i},${j},${d}`,m);for(let x=0;x<m.F.length;x++){stats.F+=m.F[x];stats.G+=m.G[x];stats.selected+=m.Sel[x];stats.unclassified+=m.Un[x];}}
 let diag={},ref={};for(let m of ['F','G','union']){diag[m]=detectMasked(p.S,cache,m);ref[m]=detectMasked(k0.S,cache,m)}
 function originalMasks(H){return H.map(h=>{let z=cache.get(`${h.i},${h.j},${h.offset}`);return Object.fromEntries(['F','G','Sel','Un'].map(c=>[c,Array.from(z[c]).map((v,i)=>v?i:-1).filter(i=>i>=h.start&&i<h.end)]));});}
 return {id:p.id,trial:p.trial,language:p.language,stage:p.stage,source_hash:p.source_hash,key_hash:p.key_hash,stats,diag,ref,masks:originalMasks(p.H),k0masks:originalMasks(k0.H)};
}
async function main(){const [src,dst]=process.argv.slice(2);let fd=fs.openSync(dst,'wx');let lines=readline.createInterface({input:fs.createReadStream(src),crlfDelay:Infinity}),rows=0;for await(const line of lines){if(!line)continue;let q=JSON.parse(line);let z=work(q.p,q.k0);fs.writeSync(fd,JSON.stringify(z)+'\n');rows++;}fs.closeSync(fd);process.stderr.write(JSON.stringify({rows})+'\n');}
if(require.main===module)main();module.exports={work,trace,calcMask,detectMasked};
