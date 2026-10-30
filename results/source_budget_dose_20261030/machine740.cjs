'use strict';
const fs=require('fs'),crypto=require('crypto'),P=__dirname,G=P+'/generated',V=G+'/closure/vendor',old=V+'/results/marathon31_delayed_commit_20261030';
const T=require(old+'/source.cjs'),TC=require(old+'/tc109.cjs'),Core=require(old+'/core.cjs'),K=require(V+'/results/lf4_k0_fresh_replication_20261030/encoders.cjs'),Null=require(old+'/block_null.cjs'),Detector=require(old+'/detector.cjs'),F=require(G+'/closure/constructions599.cjs'),M=require(G+'/closure/machines599.cjs');
const ids=F.ids,same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function rng(...tags){let s=crypto.createHash('sha256').update(JSON.stringify([735000000,...tags])).digest().readUInt32LE(0);return {below(n){s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return Math.floor(((t^t>>>14)>>>0)/4294967296*n);}};}
function key(id,core,A,trial,N=83){
 if(id==='K0'){let z=K.key('K0',core,trial);return {...z,id,kind:'K0',d:0,guard:true,spare:ids(N).find(i=>!z.read.includes(i))};}
 if(id==='R_6_3'){
  const k=F.make('SND',3,A,trial,N,core.deck.slice());let orders=k.tapes.map((ps,a)=>{let cut=Math.floor(Math.floor(N/2)/2),x=F.shuffle(ps.slice(0,cut),rng('rail-order',trial,a,0)),y=F.shuffle(ps.slice(cut),rng('rail-order',trial,a,1)),out=[],nx=0,ny=0;
   for(let j=1;j<=Math.floor(N/2);j++)out.push(Math.round(cut*j/Math.floor(N/2))>Math.round(cut*(j-1)/Math.floor(N/2))?x[nx++]:y[ny++]);return out;});
  k.tapes=orders.map(ps=>ps.slice(0,Math.min(6,Math.floor(N/2))));k.actions=k.tapes.map(ps=>{let z=ids(N);for(const[x,y]of ps)[z[x],z[y]]=[z[y],z[x]];return z.map(p=>k.S[p]);});return {...k,id};
 }
 if(!['IRREG_R6_3','IRREG_8_0','IRREG_6_1','IRREG_8_1'].includes(id))throw Error('arm');
 const [dose,delay]=id==='IRREG_R6_3'?[6,3]:id==='IRREG_8_0'?[8,0]:id==='IRREG_6_1'?[6,1]:[8,1];
 let r=rng('independent-bank',trial,N,A),extra=N-2*A,total=extra+A-1;
 const cuts=F.shuffle(ids(total),r).slice(0,A-1).sort((a,b)=>a-b),gaps=[],marks=[-1,...cuts,total];for(let i=1;i<marks.length;i++)gaps.push(2+marks[i]-marks[i-1]-1);
 let at=r.below(N),read=[];for(const d of gaps){read.push(at);at=(at+d)%N;}
 if(new Set(read).size!==A||read.some(x=>read.includes((x+1)%N)))throw Error('bad independent bank');
 const complement=ids(N).filter(x=>!read.includes(x)),j=Math.min(dose/2,Math.floor(A/2),Math.floor(complement.length/2)),S=ids(N).map(x=>(x+1)%N),tapes=ids(A).map(a=>[...F.match(read,rng('new-tape',trial,N,a,0)).slice(0,j),...F.match(complement,rng('new-tape',trial,N,a,1)).slice(0,j)]),actions=tapes.map(ps=>{let z=ids(N);for(const[x,y]of ps)[z[x],z[y]]=[z[y],z[x]];return z.map(x=>S[x]);});
 return {id,kind:'IRREG',d:delay,deck:core.deck.slice(),read,S,tapes,actions,guard:false,spare:complement[0],dose:2*j,key_law:id==='IRREG_R6_3'?'uniform independent A-subset C_N; rotating bank modulo A; three disjoint swaps each side':'uniform independent A-subset C_N; rotating bank modulo A; dose/2 disjoint swaps each side'};
}
function codec(k,seq,decode=false,start=null){if(k.kind!=='IRREG')return M.codec(k,seq,decode,start);
 let s=start||M.initial(k),out=[];
 for(const v of seq){const shift=s.q.reduce((x,a)=>x+(a<0?0:a+1),0),sites=k.read.map((_,a)=>k.read[(a+shift)%k.read.length]),faces=sites.map(p=>s.D[p]),a=decode?faces.indexOf(v):v;if(a<0||a>=k.read.length)throw Error('decode');let c=faces[a],old=k.d?s.q[0]:a,U=old<0?k.S:k.actions[old];out.push(decode?a:c);s={D:U.map(p=>s.D[p]),q:k.d?s.q.slice(1).concat(a):[],h:[],last:c};}
 return {out,guards:0,selected_guards:0,state:s};
}
function run(src,dst,end){const jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');
 for(const q of jobs){if(Date.now()/1000>=+end)throw Error('deadline');let spec={id:'TB3',trial:q.trial,source_trial:q.trial,key_trial:q.trial,m:16,level:3,c:.015673386,stage:q.stage},b=T.packet(spec);let core=Core.key('RA12',b.key,q.trial);
  for(const id of (q.arms||['K0','R_6_3','IRREG_R6_3','IRREG_8_0','IRREG_6_1','IRREG_8_1'])){const k=key(id,core,b.key.read.length,q.trial),enc=b.pt.map(s=>codec(k,s)),S=enc.map(z=>z.out);if(!same(b.pt,S.map(s=>codec(k,s,true).out)))throw Error('roundtrip');let H=Detector.detect(S).H;
   const p={trial:q.trial,id,stage:q.stage,control:false,pt:b.pt,S,H,key:k,book:b.book,language:q.trial%9<3?'en':'fi',guards:enc.reduce((s,x)=>s+x.guards,0),selected_guards:enc.reduce((s,x)=>s+x.selected_guards,0),output_class_F:core.regionF.map(x=>core.deck[x])};fs.writeSync(fd,JSON.stringify(p)+'\n');
   if(q.null){let n=Null.draw(p);fs.writeSync(fd,JSON.stringify({trial:q.trial,id:id+'_NULL',parent_id:id,stage:q.stage,control:true,S:n.S,H:Detector.detect(n.S).H,null_receipt:n.null_receipt,book:p.book,language:p.language,guards:0,selected_guards:0,output_class_F:p.output_class_F})+'\n');}
  }
  process.stderr.write(q.trial+'\n');
 }fs.closeSync(fd);
}
module.exports={key,codec,rng};if(require.main===module)run(...process.argv.slice(2));
