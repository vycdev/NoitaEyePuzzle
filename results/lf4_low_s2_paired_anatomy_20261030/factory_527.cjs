'use strict';
// Owned source/key adapter: execute only source construction and key functions.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const O=__dirname,ROOT=path.resolve(O,'../..');
const auth=JSON.parse(fs.readFileSync(path.join(O,'AUTHENTICATION.json'))),read=fs.readFileSync;
const allowed=new Set(auth.static.map(x=>x.actual).filter(Boolean));
for(const x of auth.static){if(x.missing)throw Error('missing pin');const b=read(x.actual);if(crypto.createHash('sha256').update(b).digest('hex')!==x.sha256)throw Error('pin '+x.actual);}
// Remap pinned lane1 absolute reads to the authenticated clone, reject unlisted reads.
fs.readFileSync=function(p,...args){if(typeof p==='string'){let q=path.resolve(p);if(q.startsWith('/Users/vycdev/code/NoitaEyePuzzle/'))q=ROOT+q.slice('/Users/vycdev/code/NoitaEyePuzzle'.length);if(!allowed.has(q))throw Error('unlisted '+q);return read(q,...args);}return read(p,...args);};
const R=require(ROOT+'/scripts/related_text_models_20261025.cjs');
const Q=require(ROOT+'/scripts/s2_robust_null_20261029.cjs');
const Books=require(ROOT+'/scripts/repetition_structure_20261029.cjs');
const TC=require(ROOT+'/results/marathon18_late_resync_20261029/tc109.cjs');
const Keys=require(ROOT+'/results/marathon18_late_resync_20261029/encoders.cjs');
const D=require(ROOT+'/scripts/marathon8b_detector_20261029.cjs');
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),tree=S=>S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t)));
function rand(...tags){return R.A.rng(crypto.createHash('sha256').update(JSON.stringify([305000000,...tags])).digest().readUInt32LE(0));}
function forks(){
 const pair=R.ids(9).map(()=>Array(9).fill(0));let z=0,out=[];
 for(let i=0;i<9;i++)for(let j=i+1;j<9;j++)pair[i][j]=pair[j][i]=R.PREFIX[z++];
 for(let t=0;t<=24;t++){const done=new Set();for(let i=0;i<9;i++)if(!done.has(i)){
  const parent=R.ids(9).filter(j=>j===i||pair[i][j]>=t);parent.forEach(j=>done.add(j));const children=[],used=new Set();
  for(const j of parent)if(!used.has(j)){const g=parent.filter(h=>h===j||pair[j][h]>t);g.forEach(h=>used.add(h));children.push(g);}
  if(children.length>1)out.push({fork:t,parent,children});
 }}return out;
}
function editedSource(q){
 const source=Q.source(q.source_trial,'A'),book=Books.load()[q.source_trial%9],r=rand('source',q.id,q.trial),F=forks();
 const protectedSites=R.ids(9).map(()=>new Set());
 for(const e of source.events||[])for(let t=e.at;t<e.at+e.tokens.length;t++)protectedSites[e.body].add(t);
 const rejects={opening_tree:0,doubles:0},rejected_plans=[];
 for(let attempt=1;attempt<=100000;attempt++){
  const pt=source.pt.map(s=>s.slice()),edits=[];
  for(const f of F){
   const members=f.children[r.below(f.children.length)],L=q.id==='TB3'?3:q.id==='TB6'?6:q.id==='TF'?6+r.below(7):8+r.below(25),at=f.fork+1;
   const start=r.below(book.text.length-L+1),tokens=Array.from(book.text.slice(start,start+L),x=>book.alphabet.indexOf(x));
   let changed=0,masked=0;
   if(q.id==='TF'){
    // Hierarchical latent law: later descendant forks supersede parent plans.
    // Restore this node's distinct fork letters, then install its common tail.
    for(const child of f.children)for(const i of child)pt[i][f.fork]=source.pt[i][f.fork];
    const tailStart=r.below(book.text.length-64+1),tail=Array.from(book.text.slice(tailStart,tailStart+64),x=>book.alphabet.indexOf(x));
    for(const i of f.parent)for(let k=0;k<64&&at+L+k<pt[i].length;k++)pt[i][at+L+k]=tail[k];
    edits.push({...f,members,L,at,start,tokens,tailStart,tail,latent_common_length:64});
   }
   if(q.id==='TM'){
    for(let k=0;k<L;k++){
     const t=at+k;if(!r.below(2))continue;
     if(members.some(i=>t>=pt[i].length||protectedSites[i].has(t))){masked++;continue;}
     let a=r.below(book.alphabet.length-1);if(a>=pt[members[0]][t])a++;
     for(const i of members){changed+=pt[i][t]!==a;pt[i][t]=a;}
    }
   }else for(const i of members){changed+=tokens.reduce((n,a,k)=>n+(pt[i][at+k]!==a),0);pt[i].splice(at,L,...tokens);}
   if(q.id!=='TF')edits.push({...f,members,L,at,start,tokens,changed,masked});
  }
  if(!same(tree(pt),R.PREFIX)){rejects.opening_tree++;rejected_plans.push({attempt,reason:'opening_tree',edits});continue;}
  return {...source,pt,edits,rejected_plans,structural_attempts:attempt,rejections:rejects,baseline_source_hash:sha(source.pt),baseline_events:source.events};
 }throw Error('source structural cap');
}

const request=JSON.parse(read(0,'utf8'));
if(request.mode==='detect')process.stdout.write(JSON.stringify(request.packets.map(S=>D.detect(S).canonical)));
else for(const trial of request.ids){
 const q={id:'TB3',trial,source_trial:trial,key_trial:trial,m:16,level:3,c:.015673386,stage:'305'};
 const source=editedSource(q),key16=TC.makeKey(q,source.alphabet.length),key=Keys.key('RA12',key16,trial);
 process.stdout.write(JSON.stringify({trial,language:trial%9<3?'en':'fi',book:source.book,pt:source.pt,key,source_hash:sha(source.pt),key_hash:sha(key),key16_hash:sha(key16),structural_attempts:source.structural_attempts})+'\n');
}
