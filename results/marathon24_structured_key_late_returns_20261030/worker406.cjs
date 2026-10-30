'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto'),ROOT=path.resolve(__dirname,'../..'),old=fs.readFileSync,seen=new Set();
const closure=JSON.parse(old.call(fs,__dirname+'/INPUT_CLOSURE.json')),allow=new Set(closure.files.map(x=>path.resolve(x.path)));
fs.readFileSync=function(p,...args){if(typeof p==='string'){const s=path.resolve(p);if(s.includes('/scratch/')||(!s.startsWith(__dirname+'/')&&!allow.has(s)))throw Error('outside closure '+s);seen.add(s);}return old.call(this,p,...args);};
const E=require('./canonical406.cjs'),K=require('./keys406.cjs'),D=require(ROOT+'/results/canonical_saved_card_census_20261029/detector.cjs'),R=require(ROOT+'/scripts/related_text_models_20261025.cjs'),T=require(ROOT+'/results/marathon22_s2_late_returns_20261030/source.cjs'),BASE=require(ROOT+'/results/marathon18_late_resync_20261029/encoders.cjs');
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
function artificial(trial,A=27){const r=K.rng('artificial',trial),pair=K.ids(9).map(()=>[]);let j=0;for(let a=0;a<9;a++)for(let b=a+1;b<9;b++)pair[a][b]=pair[b][a]=R.PREFIX[j++];const pt=R.LENGTHS.map(()=>[]);
 for(let t=0;t<Math.max(...R.LENGTHS);t++){let groups=[],used=new Set(),letters=K.shuffle(K.ids(A),r);for(let i=0;i<9;i++)if(!used.has(i)){let g=K.ids(9).filter(k=>k===i||pair[i][k]>t);g.forEach(k=>used.add(k));groups.push(g);}groups.forEach((g,j)=>g.forEach(i=>{if(t<R.LENGTHS[i])pt[i].push(letters[j]);}));}return {pt,language:'artificial',book:{id:'no corpus'}};}
function packet(q,base){let k;
 if(q.stage==='rehearsal'){let S=K.ids(83).map(x=>(x+1)%83),tapes=K.ids(27).map(a=>{let p=K.ids(83);K.rotation(p,K.ids(10).map(j=>2*(a%37)+j),2*(a%5));return K.tape(p);});k={id:'K0',H:0,deck:K.ids(83),read:K.ids(27).map(a=>2*a),S,tapes,actions:tapes.map(ps=>{let p=K.ids(83);for(let [x,y]of ps)[p[x],p[y]]=[p[y],p[x]];return p.map(x=>S[x]);}),params:{rehearsal_only:true,fixed_public_key:true}};}
 else if(q.id==='K0'){let b=BASE.key('RA12',base.key,q.trial);k={...b,id:'K0',H:0,tapes:b.core_pairs};}
 else k=K.make(q.id,base.pt.flat().reduce((m,a)=>Math.max(m,a),0)>=27?30:27,q.trial);
 // Source alphabet is carried explicitly; a corpus window need not use every letter.
 if(q.stage!=='rehearsal'&&q.id!=='K0')k=K.make(q.id,base.key.read.length,q.trial);
 const S=base.pt.map(pt=>{const z=E.codec(k,pt);if(z.guards!==0)throw Error('active guard');R.eq(E.codec(k,z.out,true).out,pt);return z.out;});
 R.eq(S.map(s=>s.length),R.LENGTHS);R.eq(S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX);
 return {...q,S,pt:base.pt,key:k,H:D.detect(S).H,source_hash:sha(base.pt),key_hash:sha(k),language:base.language,book:base.book,edits:base.edits||[],source_attempts:base.structural_attempts||1};
}
const [src,dst,deadline]=process.argv.slice(2),jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');let previous=null,base=null;
for(let i=0;i<jobs.length;i++){
 const q=jobs[i];if(Date.now()/1000>=+deadline)throw Error('stage deadline');
 if(previous!==q.trial){base=q.stage==='rehearsal'?artificial(q.trial):T.packet({id:'TB3',trial:q.trial,source_trial:q.trial,key_trial:q.trial,m:16,level:3,c:.015673386,stage:q.stage});previous=q.trial;}
 const p=packet(q,base);fs.writeSync(fd,JSON.stringify(p)+'\n');
 if(q.make_null){const n=require('./block_null406.cjs').draw(p);fs.writeSync(fd,JSON.stringify({...q,id:q.id+'_NULL',parent_id:q.id,control:true,S:n.S,H:D.detect(n.S).H,language:p.language,book:p.book,source_hash:p.source_hash,null_receipt:n.null_receipt})+'\n');}
 process.stderr.write(JSON.stringify({done:i+1,total:jobs.length,id:q.id,trial:q.trial})+'\n');
}
fs.closeSync(fd);fs.writeFileSync(dst+'.IO.json',JSON.stringify([...seen].sort(),null,2)+'\n');
