'use strict';
const fs=require('fs'),M=require('./machine748.cjs'),{ids,rng,shuffle,hash,W}=M;
function inverse(p){let z=[];p.forEach((v,j)=>z[v]=j);return z;}
function graph(k){
 const N=k.S.length,adj=ids(N).map(()=>new Set());for(const u of k.actions)u.forEach((y,x)=>{adj[x].add(y);adj[y].add(x);});
 const color=Array(N).fill(-1),components=[];let used=new Set();
 for(let root=0;root<N;root++)if(color[root]<0){let q=[root],members=[],bipartite=true;color[root]=0;
  while(q.length){const x=q.pop();members.push(x);for(const y of adj[x]){if(color[y]<0){color[y]=color[x]^1;q.push(y);}else if(color[y]===color[x])bipartite=false;}}
  const readers=k.read.filter(x=>members.includes(x));if(readers.length)members.forEach(x=>used.add(x));components.push({size:members.length,readers:readers.length,bipartite});
 }
 return {reachable_sites:used.size,unused_label_bound:N-used.size,components,universal_flip_coloring:components.filter(c=>c.readers).every(c=>c.bipartite),clock_period:1,reader_bank:k.read.length};
}
function certify(dest){let rows=[],rejections={};const arms=['K0','R_6_3',...['SHUFFLE_LEAK_010','SHUFFLE_LEAK_020','SHUFFLE_LEAK_035','SHUFFLE_LEAK_050','SHUFFLE_LEAK_100','READER_SPREAD_010','READER_SPREAD_025','READER_SPREAD_050','READER_SPREAD_075','READER_SPREAD_100','SWAP_CROSS_010','SWAP_CROSS_025','SWAP_CROSS_050','SWAP_CROSS_075','SWAP_CROSS_100']];
 for(let i=0;i<40;i++){let A=i%2?30:27,trial=748002000+i,c=M.core(A,trial),baseline=W.key('K0',c,A,trial);
  for(const shape of ['SHUFFLE_LEAK','READER_SPREAD','SWAP_CROSS'])if(hash(M.key(shape,c,A,trial,0))!==hash(baseline))throw Error('sigma0 identity');
  for(const id of arms){let k=M.key(id,c,A,trial),r=rng('certificate',trial,id),seq=ids(1027).map((_,j)=>j<A?j:r.below(A)),enc=W.codec(k,seq),dec=W.codec(k,enc.out,true);
   if(JSON.stringify(seq)!==JSON.stringify(dec.out)||enc.out.some((x,j)=>j&&x===enc.out[j-1]))throw Error('codec certificate');
   if(k.kind==='K0')for(let a=0;a<A;a++)if(k.read.some(p=>k.actions[a][p]===k.read[a]))throw Error('guard premise');
   if(enc.guards||enc.selected_guards)throw Error('active guard');
   // Arbitrary left label permutation, arbitrary starting deck, same fixed right actions.
   let D=shuffle(ids(83),r),perm=shuffle(ids(83),r),E=D.map(x=>perm[x]),start=deck=>({D:deck,q:Array(k.d).fill(-1),h:[],last:-1});
   let a=W.codec(k,seq,false,start(D)).out,b=W.codec(k,seq,false,start(E)).out;if(a.some((x,j)=>perm[x]!==b[j]))throw Error('covariance');
   let d=M.dose(k,id);if(id!=='R_6_3'){let rr=rejections[id]||(rejections[id]={accepted:0,attempts:0,max:0});rr.accepted+=A;rr.attempts+=k.core_attempts.reduce((x,y)=>x+y,0);rr.max=Math.max(rr.max,...k.core_attempts);}
   rows.push({trial,id,A,key_hash:hash(k),characters:seq.length,roundtrip:true,no_doubles:true,covariance:true,guard_inactive:true,dose:d,signature:graph(k)});
  }
 }
 fs.writeFileSync(dest,JSON.stringify({status:'PASS',prime:83,keys_per_arm:40,alphabet_balance:{27:20,30:20},sigma0_full_key_hash_checks:120,rows,rejections,shape_rejection_drop_threshold:.99,shapes_dropped:Object.entries(rejections).filter(([a,r])=>1-r.accepted/r.attempts>.99).map(([a])=>a),signature_kills_on_references:'illegal permutation, no-double or covariance failure; K0 and R63 spare all40; graph signatures descriptive before statistics'}));
}
module.exports={graph};if(require.main===module)certify(process.argv[2]);
