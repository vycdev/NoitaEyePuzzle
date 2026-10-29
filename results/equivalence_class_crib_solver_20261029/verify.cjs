'use strict';
// Separate-code physical inverse-action replay and global class normalisation.
const fs=require('fs'), path=require('path'), crypto=require('crypto');
const root=__dirname;
const exists=name=>fs.existsSync(path.join(root,name));
const load=name=>JSON.parse(fs.readFileSync(path.join(root,name),'utf8'));
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const check=(value,message)=>{if(!value)throw Error(message);};
const canonical=pt=>{const names=new Map();return pt.map(row=>row.map(x=>{if(!names.has(x))names.set(x,names.size);return names.get(x);}));};
const classHash=pt=>crypto.createHash('sha256').update(JSON.stringify(canonical(pt))).digest('hex');
const count={legal_keys:0, complete_reencryptions:0, incomplete_decodes:0, characters:0, class_canonicalisations:0, recovery_witnesses:0, null_invariants:0};
function legal(k){
  const sites=Array.from({length:k.n},(_,i)=>i);
  check(eq([...k.S].sort((a,b)=>a-b),sites),'S permutation');
  check(k.read.length===k.a&&new Set(k.read).size===k.a&&k.read.every(x=>x>=0&&x<k.n),'readers');
  check(k.actions.length===k.a&&k.pairs.length===k.a,'action count');
  const inv=[];
  for(let a=0;a<k.a;++a){
    let U=[...k.S];check(k.pairs[a].length===k.m,'factor count');
    for(const [x,y]of k.pairs[a]){check(x!==y&&x>=0&&y>=0&&x<k.n&&y<k.n,'factor domain');[U[x],U[y]]=[U[y],U[x]];}
    check(eq(U,k.actions[a]),'factor composition');
    check(k.read.every(r=>U[r]!==k.read[a]),'universal no-double');
    let I=Array(k.n);U.forEach((y,x)=>I[y]=x);inv.push(I);
  }
  ++count.legal_keys;return inv;
}
function decode(k,ct,inv){
  const output=[];
  for(const row of ct){let pos=Array.from({length:k.n},(_,i)=>i),pt=[];
    for(const label of row){let a=k.read.indexOf(pos[label]);if(a<0)return null;pt.push(a);pos=pos.map(p=>inv[a][p]);}output.push(pt);
  }return output;
}
function encode(k,pt,inv){
  return pt.map(row=>{let pos=Array.from({length:k.n},(_,i)=>i),ct=[];
    for(const a of row){ct.push(pos.indexOf(k.read[a]));pos=pos.map(p=>inv[a][p]);}return ct;
  });
}
function witness(k,pt,ct){
  const inv=legal(k),decoded=decode(k,ct,inv);
  check(eq(decoded,pt),'full decode agreement');check(eq(encode(k,pt,inv),ct),'exact physical re-encryption');
  ++count.complete_reencryptions;count.characters+=pt.flat().length;return pt;
}
function bestCorrect(guess,truth,a){
  const m=Array.from({length:a},()=>Array(a).fill(0));
  guess.forEach((row,i)=>row.forEach((x,t)=>++m[x][truth[i][t]]));let best=0;
  function recurse(x,used,total){if(x===a){best=Math.max(best,total);return;}for(let y=0;y<a;++y)if(!(used&(1<<y)))recurse(x+1,used|(1<<y),total+m[x][y]);}
  recurse(0,0,0);return best;
}
function endpoint(row,answer,packet){
  witness(row.key,row.plaintext,packet.ciphertext);
  check(classHash(row.plaintext)===row.class_sha256,'canonical class hash');
  check((!eq(canonical(row.plaintext),canonical(answer.plaintext)))===row.wrong_class,'global class comparison');
  if(row.correct!==undefined)check(bestCorrect(row.plaintext,answer.plaintext,row.key.a)===row.correct,'best global relabelling');
  ++count.class_canonicalisations;
}
for(let id=157000100;id<157000108;++id){
  const packet=load(`generated/stage0/generated/calibration/input_${id}.json`),answer=load(`generated/stage0/generated/calibration/answer_${id}.json`);
  witness(answer.key,answer.plaintext,packet.ciphertext);
  const rows=load(`generated/stage0/generated/calibration/rows_${id}.json`), keys=load(`generated/stage0/generated/calibration/wrong_keys_${id}.json`);
  keys.forEach((k,i)=>{const inv=legal(k),pt=decode(k,packet.ciphertext,inv);check(Boolean(pt)===rows[i].full_decode,'step157 complete decode');if(pt){check(eq(encode(k,pt,inv),packet.ciphertext),'step157 control replay');++count.complete_reencryptions;count.characters+=pt.flat().length;}else ++count.incomplete_decodes;});
}
if(exists('YIELD_PILOT.json'))for(const item of load('YIELD_PILOT.json').cases){
  const id=item.case,packet=load(`generated/pilot/input_${id}.json`),answer=load(`generated/pilot/answer_${id}.json`);
  witness(answer.key,answer.plaintext,packet.ciphertext);
  const rows=load(`generated/pilot/endpoints_${id}.json`);rows.forEach(r=>endpoint(r,answer,packet));
  const unique=new Set(rows.filter(r=>r.wrong_class).map(r=>r.class_sha256));check(unique.size===item.distinct_wrong_classes,'pilot class count');
}
if(exists('CLASS_CALIBRATION_CHECKPOINT.json'))for(const item of load('CLASS_CALIBRATION_CHECKPOINT.json').cases){
  const id=item.case,packet=load(`generated/calibration/input_${id}.json`),answer=load(`generated/calibration/answer_${id}.json`);
  witness(answer.key,answer.plaintext,packet.ciphertext);
  load(`generated/calibration/controls_${id}.json`).forEach(r=>endpoint(r,answer,packet));
}
const lcp=(x,y)=>{let t=0;while(t<Math.min(x.length,y.length)&&x[t]===y[t])++t;return t;};
for(const n of [11,17])if(exists(`N${n}_OUTPUT_SEALS.json`)){
  const inputs=load(`N${n}_INPUT_SEALS.json`),seals=load(`N${n}_OUTPUT_SEALS.json`),answers=load(inputs.answers);
  for(const input of inputs.inputs){
    if(input.kind!=='null')continue;
    const nullPacket=load(input.input),plant=load(input.input.replace('_null_input.json','_input.json'));
    plant.ciphertext.forEach((row,i)=>{const other=nullPacket.ciphertext[i],opening=Math.max(...plant.ciphertext.filter((_,j)=>i!==j).map(other=>lcp(row,other)))+1;
      check(eq(row.slice(0,opening),other.slice(0,opening)),'null opening preservation');
      for(let t=0;t<row.length;++t)for(let s=0;s<t;++s)check((row[t]===row[s])===(other[t]===other[s]),'null within-body isomorphism');
    });++count.null_invariants;
  }
  const grade=exists(`N${n}_RECOVERY.json`)?load(`N${n}_RECOVERY.json`):null;
  for(const item of seals.seals){
    const packet=load(item.input),out=load(item.output),catalog=load(item.witness_catalog);
    check(catalog.length===out.distinct_witnesses,'all search witnesses captured');
    for(const selected of catalog){witness(selected.key,selected.plaintext,packet.ciphertext);++count.recovery_witnesses;++count.class_canonicalisations;canonical(selected.plaintext);}
    for(const selected of out.beam)check(catalog.some(c=>eq(c.key,selected.key)&&eq(c.plaintext,selected.plaintext)),'beam witness captured');
    if(item.kind==='plant'){
      const truth=answers[item.id];witness(truth.key,truth.plaintext,packet.ciphertext);
      if(out.beam.length&&grade){const row=grade.rows.find(r=>r.id===item.id),selected=out.beam[0];check(bestCorrect(selected.plaintext,truth.plaintext,packet.params.a)===row.correct,'recovery accuracy');check(classHash(selected.plaintext)===row.selected_class_sha256,'recovery canonicalisation');}
    }
  }
}
const result={reading:'PASS',...count,implementation:'separate JavaScript inverse-action physical replay, first-occurrence class canonicalisation and exhaustive global assignment'};
fs.writeFileSync(path.join(root,'INDEPENDENT_REPLAY.json'),JSON.stringify(result,null,2)+'\n');console.log(JSON.stringify(result));
