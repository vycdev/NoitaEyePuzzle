'use strict';
// Independent implementation of the inherited feasibility-conditioned null channel.
const fs=require('fs'),readline=require('readline'),F=require('./factory751.cjs');
const hist=s=>{let n=Array(83).fill(0);for(const x of s)n[x]++;return n;};
function draw(q){
 const S=q.S,r=F.rng('own-null',q.trial,q.id),N=S.length,L=S.map(s=>s.length),H=q.H;
 const fixed=S.map((s,i)=>{let t=0;for(let j=0;j<N;j++)if(j!==i){let p=0;while(p<Math.min(L[i],L[j])&&s[p]===S[j][p])p++;t=Math.max(t,p);}return Array.from({length:L[i]},(_,p)=>p<=t);});
 const protectedPos=L.map(n=>Array(n).fill(false)),target=S.map(hist);for(const h of H)for(let p=0;p<h.length;p++){protectedPos[h.i][h.start+p]=true;protectedPos[h.j][h.other_start+p]=true;}
 const locked=new Set();for(let i=0;i<N;i++)for(let p=0;p<L[i];p++)if(fixed[i][p]&&protectedPos[i][p])locked.add(S[i][p]);
 function feasible(P){let template=[];for(let i=0;i<N;i++){let row=[],left=target[i].slice();for(let p=0;p<L[i];p++){let x=fixed[i][p]?S[i][p]:protectedPos[i][p]?P[S[i][p]]:-1;row.push(x);if(x>=0&&--left[x]<0)return null;if(p&&x>=0&&x===row[p-1])return null;}template.push(row);}return template;}
 let P=Array.from({length:83},(_,i)=>i),accepted=0;
 for(let k=0;k<2048;k++){let x=r.below(83),y=r.below(83);if(x===y||locked.has(x)||locked.has(y))continue;let candidate=P.slice();[candidate[x],candidate[y]]=[candidate[y],candidate[x]];if(feasible(candidate)){P=candidate;accepted++;}}
 let T=feasible(P),attempts=[];
 for(let i=0;i<N;i++){let left=target[i].slice(),places=[];T[i].forEach((x,p)=>{if(x<0)places.push(p);else left[x]--;});let labels=[];left.forEach((n,x)=>{for(let j=0;j<n;j++)labels.push(x);});let ok=false;
  for(let k=1;k<=100000;k++){let shuffled=F.shuffle(labels,r),row=T[i].slice();places.forEach((p,j)=>row[p]=shuffled[j]);if(row.every((x,p)=>!p||x!==row[p-1])){T[i]=row;attempts.push(k);ok=true;break;}}if(!ok)throw Error('null residual rejection cap');
 }
 return {S:T,null_receipt:{P,accepted,proposals:2048,attempts,method:'feasibility-conditioned common label permutation on independently detected passages; fixed opening and divergence; residual histogram shuffle, reject doubles; no mixing certificate'}};
}
async function main(){let[src,dst]=process.argv.slice(2),fd=fs.openSync(dst,'w');for await(const line of readline.createInterface({input:fs.createReadStream(src),crlfDelay:Infinity})){if(!line)continue;let q=JSON.parse(line);const z=draw(q);fs.writeSync(fd,JSON.stringify({...q,...z,id:q.id+'_NULL',parent_id:q.id,control:true,key:undefined,pt:undefined,H:undefined,role_seal:undefined})+'\n');}fs.closeSync(fd);}
module.exports={draw};if(require.main===module)main().catch(e=>{console.error(e);process.exitCode=1;});
