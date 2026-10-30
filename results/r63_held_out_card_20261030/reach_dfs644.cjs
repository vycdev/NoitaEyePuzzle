'use strict';
// Bounded constructive S1 source-pair search, independent of the card verdict.
const fs=require('fs'),W=require('./worker621.cjs'),dst=process.argv[2],deadline=+process.argv[3];
const want=[...Array(24).fill(true),...Array.from({length:25},(_,t)=>!(t<4||t>=8&&t<12))];
let nodes=0,found=null,attempts=[];
for(let attempt=0;attempt<32&&!found&&Date.now()/1000<deadline;attempt++){
 const trial=644500000+attempt,{base:b,core}=W.base(trial,'constructive_S1'),A=b.key.read.length;
 const lk=W.key('R_6_3',core,A,trial),rk=JSON.parse(JSON.stringify(lk)),ident=Array.from({length:83},(_,i)=>i);
 const kl={...lk,deck:ident},kr={...rk,deck:ident},op=b.pt[0].slice(0,24);
 let l=W.M.initial(kl),r=W.M.initial(kr),f=new Map(),rev=new Map();
 for(const a of op){const x=W.M.tick(kl,l,a),y=W.M.tick(kr,r,a);l=x.state;r=y.state;f.set(y.value,x.value);rev.set(x.value,y.value);}
 const rng=W.rand('constructive-dfs',trial),order=()=>W.F.shuffle(ident.slice(0,A),rng);
 function dfs(t,l,r,f,rev,bad,left,right){
  nodes++;if(nodes>300000||Date.now()/1000>=deadline)return null;
  if(t===25)return {left_key:lk,right_key:rk,left_plain:op.concat(left),right_plain:op.concat(right),mapping:[...f],forbidden:[...bad].map(s=>s.split(',').map(Number)),trial,book:b.book,alphabet_size:A,nodes,source_definition:'Public TB3 opening24, then chosen valid alphabet tokens; equal continuations except two4-symbol unequal blocks at24..27 and32..35. Tokens are chosen constructively, not sampled from the prose prior.'};
  const equal=want[24+t],xs=order(),ys=order();
  for(const a of xs)for(const b of equal?[a]:ys){
   if(!equal&&a===b)continue;
   const x=W.M.tick(kl,l,a),y=W.M.tick(kr,r,b),fx=f.get(y.value),rx=rev.get(x.value),edge=y.value+','+x.value;
   if(equal){if(fx!==undefined&&fx!==x.value||rx!==undefined&&rx!==y.value||bad.has(edge))continue;}
   else if(fx===x.value)continue;
   const ff=new Map(f),rr=new Map(rev),bb=new Set(bad);
   if(equal){ff.set(y.value,x.value);rr.set(x.value,y.value);}else bb.add(edge);
   const ans=dfs(t+1,x.state,y.state,ff,rr,bb,left.concat(a),right.concat(b));if(ans)return ans;
   if(nodes>300000||Date.now()/1000>=deadline)return null;
  }
  return null;
 }
 found=dfs(0,l,r,f,rev,new Set(),[],[]);attempts.push({trial,found:!!found,cumulative_nodes:nodes});
}
fs.writeFileSync(dst,JSON.stringify({found,attempts,nodes})+'\n');
