'use strict';
const fs=require('fs'),P=require('./physical704.cjs'),base=__dirname+'/generated/mirror';
const Dice=require(base+'/lock_controls/machines523.cjs'),Batch=require(base+'/lock_controls/machines650.cjs'),K=require(base+'/reused611/vendor/results/lf4_k0_fresh_replication_20261030/encoders.cjs');
function preserves(actions,part){return actions.every(u=>{let image=new Map();for(let x=0;x<u.length;x++){let a=part[x],b=part[u[x]];if(image.has(a)&&image.get(a)!==b)return false;image.set(a,b);}return new Set(image.values()).size===image.size;});}
function pairBlocks(actions,n){let bad=[];
 for(let b=1;b<n;b++){let parent=P.ids(n),todo=[[0,b]],j=0;function root(x){while(parent[x]!==x)x=parent[x];return x;}
  for(;j<todo.length;j++){let[x,y]=todo[j];x=root(x);y=root(y);if(x===y)continue;parent[x]=y;for(const u of actions)todo.push([u[x],u[y]]);}
  const k=new Set(P.ids(n).map(root)).size;if(k>1&&k<n)bad.push({b,classes:k});
 }return bad;
}
function phases(n,A,fn){
 let support=Array.from({length:12},(_,i)=>Array.from({length:i+1},()=>new Set())),motifs=[];
 for(let depth=1;depth<=8;depth++)for(let code=0;code<2**depth;code++){
  let motif=Array.from({length:depth},(_,i)=>(code>>i)&1),word=P.ids(2048).map(t=>motif[t%depth]),z=fn(word);motifs.push(motif);
  for(let t=0;t<z.length;t++)for(let p=1;p<=12;p++)support[p-1][t%p].add(z[t]);
  if(support.every(v=>v.every(s=>s.size===n)))return {full:true,motifs,length:2048,sizes:support.map(v=>v.map(s=>s.size))};
 }
 return {full:false,motifs,length:2048,sizes:support.map(v=>v.map(s=>s.size))};
}
let out=[];const proto=JSON.parse(fs.readFileSync(base+'/lock_controls/PROTOTYPES.json')).prototypes.find(x=>x.id==='DICE24'&&x.A===30),dk={...proto,D:P.ids(83)},part=[];
for(const v of dk.voices)for(let x=0;x<v.mul.length;x++)part[v.offset+x]=v.offset;
const da=dk.steps.map(step=>{let u=P.ids(83);dk.voices.forEach((v,j)=>{for(let x=0;x<v.mul.length;x++)u[v.offset+x]=v.offset+v.mul[x][step[j]];});return u;});
if(!preserves(da,part)||new Set(part).size<2)throw Error('DICE fixed block control');out.push({id:'DICE24',fixed_block:true,partition:part});
const bk=Batch.key('R_BATCH_SUM',83,30),bp=phases(83,30,w=>Batch.codec(bk,w).out);if(bp.full||bp.sizes[1].every(n=>n===83))throw Error('parity control');out.push({id:'R_BATCH_SUM',periodic:bp});
for(const n of [5,7,11]){
 const read=[0,1],spare=2,S=P.ids(n).map(x=>(x+1)%n),swap=P.ids(n);[swap[0],swap[1]]=[swap[1],swap[0]];
 const key={id:'K0',H:0,n,A:2,read,spare,deck:P.ids(n),actions:[S,swap]},ph=phases(n,2,w=>K.codec(key,w).out),charts=[];
 for(const motif of ph.motifs){let D=key.deck.slice(),last=-1;for(let t=0;t<ph.length;t++){let a=motif[t%motif.length],chart=D.slice(),j=chart.indexOf(last);if(read.includes(j))[chart[j],chart[spare]]=[chart[spare],chart[j]];charts.push(chart);last=chart[a];D=key.actions[a].map(x=>D[x]);}}
 const unique=[...new Map(charts.map(c=>[c.join(','),c])).values()],bad=pairBlocks(unique,n);if(!ph.full||bad.length)throw Error('guarded K0 negative');out.push({id:'K0',n,periodic:ph,reachable_charts:unique,nontrivial_pair_generated_blocks:bad,scope:'actual guarded K0 chart witnesses, declared cycle/transposition toy keys'});
}
fs.writeFileSync(__dirname+'/LOCK_CONTROLS.json',JSON.stringify({status:'PASS',rows:out},null,2)+'\n');
