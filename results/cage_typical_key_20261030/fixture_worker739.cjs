'use strict';
const fs=require('fs'),M=require('./machines739.cjs'),W=require('./reference739.cjs'),TC=require('./reused611/vendor/results/marathon31_delayed_commit_20261030/tc109.cjs'),Core=require('./reused611/vendor/results/marathon31_delayed_commit_20261030/core.cjs'),R=require('./reused611/vendor/scripts/related_text_models_20261025.cjs'),N=require('./reused611/vendor/results/marathon31_delayed_commit_20261030/block_null.cjs');
const L=R.LENGTHS,sha=x=>require('crypto').createHash('sha256').update(JSON.stringify(x)).digest('hex');
function plaintext(A,t,profile){let r=M.rng('full-adapter-fixture',A,t),prefix=Array.from({length:9},()=>Array(9).fill(999)),p=L.map(n=>Array(n));let ix=0;for(let i=0;i<9;i++)for(let j=i+1;j<9;j++)prefix[i][j]=prefix[j][i]=R.PREFIX[ix++];
 for(let pos=0;pos<Math.max(...L);pos++){let remaining=new Set(M.ids(9).filter(i=>pos<L[i])),colors=M.shuffle(M.ids(A),r),col=0;while(remaining.size){let i=[...remaining][0],group=[...remaining].filter(j=>prefix[i][j]>pos);for(let j of group){p[j][pos]=colors[col];remaining.delete(j);}col++;}}
 if(profile!=='zero_returns'){
  for(let pos of[28,29,30,31,...M.ids(profile==='fullmask'?13:12).map(x=>36+x)])p[1][pos]=p[0][pos];
  for(let pos=21;pos<=25;pos++){p[6][pos]=0;p[7][pos]=1;p[8][pos]=2;}p[7][22]=0;p[6][26]=0;p[7][26]=1;p[8][26]=1;
 }
 if(JSON.stringify(p.flatMap((s,i)=>p.slice(i+1).map(t=>R.lcp(s,t))))!==JSON.stringify(R.PREFIX))throw Error('primitive tree');return p;}
function packet(q){let A=q.trial%9<3?27:30,pt=plaintext(A,q.trial,q.fixture_case),k,enc;
 if(q.id.includes('_c')){k=M.key(q.id,A,q.trial);k.T=k.T.map(()=>M.I.slice());k.P=k.P.map(()=>M.I.slice());k.pair=k.pair.map(row=>row.map(()=>M.I.slice()));enc=pt.map(s=>M.codec(k,s));}
 else{let b=TC.makeKey({trial:q.trial,m:16,level:3,c:.015673386},A),core=Core.key('RA12',b,q.trial);k=W.key(q.id,core,A,q.trial);enc=pt.map(s=>W.M.codec(k,s));}
 let S=enc.map(x=>x.out);return {...q,control:false,key:k,pt,S,H:W.canonical(S),book:{id:'SYNTHETIC_PRIMITIVE',language:A===27?'en':'fi'},language:A===27?'en':'fi',output_class_F:k.output_class_F||k.deck.slice(0,41),source_hash:sha(pt),key_hash:sha(k),guards:enc.reduce((v,x)=>v+x.guards,0),selected_guards:enc.reduce((v,x)=>v+x.selected_guards,0)};}
function run(src,dst){let jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');for(let q of jobs){let p=packet(q);fs.writeSync(fd,JSON.stringify(p)+'\n');if(q.null){let z=N.draw(p);fs.writeSync(fd,JSON.stringify({...q,id:q.id+'_NULL',parent_id:q.id,control:true,S:z.S,H:W.canonical(z.S),null_receipt:z.null_receipt,book:p.book,language:p.language,output_class_F:p.output_class_F,source_hash:p.source_hash,guards:0,selected_guards:0})+'\n');}}fs.closeSync(fd);}
module.exports={plaintext,packet,run};if(require.main===module)run(...process.argv.slice(2));
