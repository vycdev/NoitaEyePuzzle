// Post-answer identifiability audit, never used to select recovery outputs.
'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const {OPEN}=require('./anchor_site_crib_data_20261028.cjs');
const ROOT=path.resolve(__dirname,'..'),OUT=path.resolve(ROOT,process.env.NOITA_ANCHOR_CRIB_OUTPUT||'results/anchor_site_crib_feasibility_20261028'),GEN=path.join(OUT,'generated'),mod=x=>(x%83+83)%83;
if(!OUT.startsWith(ROOT+path.sep))throw Error('Output must remain repository-local');
const hash=x=>crypto.createHash('sha256').update(x).digest('hex');
function scan(p){
 const A=p.alphabet.length,ct=p.ciphertext,k=p.key,truth=p.plaintext.flat(),inv=new Int16Array(83),deck=new Int16Array(83),bank=new Int16Array(83),rows=[],local=[],counts={};
 const legalz=(q,a,z)=>!q.read.includes(z)&&z!==mod(q.read[a]+1);
 const legalr=(q,a,r)=>q.read.every((v,b)=>b===a||(v!==r&&v!==mod(r-1)&&v!==mod(r+1)))&&!q.dest.includes(r)&&q.dest[a]!==mod(r+1);
 function decode(q){bank.fill(-1);q.read.forEach((r,a)=>bank[r]=a);let out=[];
  for(let row of ct){q.phi.forEach((x,c)=>{inv[c]=x;deck[x]=c;});let pt=[];
   for(let t=0;t<row.length;t++){let c=row[t],x=inv[c],a=bank[mod(x+t)];if(a<0)return null;pt.push(a);let z=mod(q.dest[a]-t-1),v=deck[z];[deck[x],deck[z]]=[deck[z],deck[x]];inv[c]=z;inv[v]=x;}out.push(pt);
  }return out;
 }
 let trials=0;function test(q,type){trials++;let text=decode(q);if(!text)return;let off=q.phi[0],key={read:q.read.map(x=>mod(x-off)),dest:q.dest.map(x=>mod(x-off)),phi:q.phi.map(x=>mod(x-off))};
  counts[type]=(counts[type]||0)+1;local.push({type,key,plaintext:text});}
 test(k,'base');
 for(let a=0;a<A;a++)for(let z=0;z<83;z++)if(z!==k.dest[a]&&legalz(k,a,z)){let q={...k,dest:k.dest.slice()};q.dest[a]=z;test(q,'dest_move');}
 for(let a=0;a<A;a++)for(let r=0;r<83;r++)if(r!==k.read[a]&&legalr(k,a,r)){let q={...k,read:k.read.slice()};q.read[a]=r;test(q,'read_move');}
 for(let a=0;a<A;a++)for(let b=0;b<a;b++){let q={...k,dest:k.dest.slice()};[q.dest[a],q.dest[b]]=[q.dest[b],q.dest[a]];if(q.dest[a]!==k.dest[a]&&legalz(q,a,q.dest[a])&&legalz(q,b,q.dest[b]))test(q,'dest_exchange');}
 for(let a=0;a<83;a++)for(let b=0;b<a;b++){let q={...k,phi:k.phi.slice()};[q.phi[a],q.phi[b]]=[q.phi[b],q.phi[a]];test(q,'phi_exchange');}
 for(let level of ['opening','32','64','96']){
  let known=p.plaintext.map((row,j)=>row.slice(0,level==='opening'?OPEN[j]:+level));
  let valid=local.filter(x=>x.plaintext.every((row,j)=>known[j].every((a,t)=>row[t]===a))),keys=new Map(),texts=new Map();
  for(let x of valid){keys.set(JSON.stringify(x.key),x);texts.set(JSON.stringify(x.plaintext),x);}
  let domains=Object.fromEntries(['read','dest','phi'].map(c=>[c,k[c].map((_,i)=>new Set([...keys.values()].map(x=>x.key[c][i])))]));
  let ambiguous=Object.fromEntries(Object.entries(domains).map(([c,d])=>[c,d.map((s,i)=>s.size>1?i:-1).filter(x=>x>=0)]));
  let changed=[...texts.values()].map(x=>x.plaintext.flat().reduce((n,a,i)=>n+(a!==truth[i]),0));
  let witnesses=[...texts.values()].filter(x=>JSON.stringify(x.plaintext)!==JSON.stringify(p.plaintext)).slice(0,3).map(x=>({type:x.type,key:x.key,changed_positions:x.plaintext.flat().map((a,i)=>a===truth[i]?-1:i).filter(i=>i>=0),plaintext_sha256:hash(JSON.stringify(x.plaintext))}));
  rows.push({level,tested_full_keys:trials,local_compatible_distinct_keys:keys.size,local_compatible_distinct_plaintexts:texts.size,certified_nonfixed_component_indices:ambiguous,
   changed_characters_min:Math.min(...changed),changed_characters_max:Math.max(...changed),witnesses,
   claim:'Exact count only in enumerated single-destination/read moves, destination exchanges and deck transpositions around planted key; not exhaustive globally. Every saved key is independently replayed by Python.'});
 }
 fs.writeFileSync(path.join(GEN,`local_alternatives_${p.id}.json`),JSON.stringify(local)+'\n',{flag:'wx'});
 return {id:p.id,language:p.language,trials,valid_by_type:counts,rows};
}
if(require.main===module){if(!fs.existsSync(path.join(OUT,'FRESH_AUDIT_SEAL.json')))throw Error('All fresh outputs must be sealed first');let rows=[];for(let i=0;i<8;i++)rows.push(scan(JSON.parse(fs.readFileSync(path.join(GEN,'answers',`fresh_${i}.json`),'utf8'))));fs.writeFileSync(path.join(OUT,'IDENTIFIABILITY.json'),JSON.stringify({post_answer_only:true,rows})+'\n',{flag:'wx'});}
