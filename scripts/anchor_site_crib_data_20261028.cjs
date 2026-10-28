// Synthetic-only fixture builder. Reads exactly the two public corpus paths below.
'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const R=require('./related_text_models_20261025.cjs'),F=require('./family_discrimination_20261027.cjs');
const OUT=path.resolve(R.ROOT,process.env.NOITA_ANCHOR_CRIB_OUTPUT||'results/anchor_site_crib_feasibility_20261028'),GEN=path.join(OUT,'generated');
if(!OUT.startsWith(R.ROOT+path.sep))throw Error('Output must remain repository-local');
const OPEN=[24,24,24,5,9,5,20,20,20],SEED=202610281703;
const sha=x=>crypto.createHash('sha256').update(x).digest('hex');
function put(p,x){fs.writeFileSync(p,JSON.stringify(x)+'\n',{flag:'wx'});}
function corpus(lang){let p=path.join(R.ROOT,`results/near_class_replication_20261025/generated/CORPUS_${lang}.json`),c=JSON.parse(fs.readFileSync(p,'utf8'));
 c.words=Array.from(new Set(c.text.match(/\S+/g))).sort();c.bylen={};for(let w of c.words)(c.bylen[w.length]??=[]).push(w);
 const banks=lang==='en'?[['EAST','WEST','NORTH','SOUTH'],['FIRST','SECOND','THIRD','FOURTH'],['ONE','TWO','THREE','FOUR'],['HERE','THERE']]:[['ITÄ','LÄNSI','POHJOINEN','ETELÄ'],['ENSIMMÄINEN','TOINEN','KOLMAS','NELJÄS'],['YKSI','KAKSI','KOLME','NELJÄ'],['TÄÄLLÄ','SIELLÄ']];
 c.semantic=banks.map(b=>b.filter(w=>c.words.includes(w))).filter(b=>b.length>=2);return c;
}
function ring(k){let x=Array(83).fill(-1),p=k.deck.indexOf(0);for(let i=0;i<83;i++){R.assert(x[p]<0);x[p]=i;p=k.Q[p];}R.assert(p===k.deck.indexOf(0));return {read:k.read.map(p=>x[p]),dest:k.target.map(p=>x[p]),phi:R.ids(83).map(c=>x[k.deck.indexOf(c)])};}
function packet(p,level){let known=p.plaintext.map((s,j)=>s.slice(0,level==='opening'?OPEN[j]:+level));return {A:p.alphabet.length,alphabet:p.alphabet,ciphertext:p.ciphertext,known};}
function textPacket(p){let s=`${p.A} ${p.ciphertext.length}\n`;for(let j=0;j<p.ciphertext.length;j++)s+=`${p.ciphertext[j].length} ${p.known[j].length}\n${p.known[j].join(' ')}\n${p.ciphertext[j].join(' ')}\n`;return s;}
function make(suite,count){let manifest=[],corpora={en:corpus('en'),fi:corpus('fi')};
 for(let i=0;i<count;i++){let lang=i%2?'fi':'en',c=corpora[lang],batch=suite==='development'?100:200;
  let pt=R.source(c,R.cells()[25],R.A.rng(SEED+batch*100000+i*107));
  let k=F.key('cycle83_anchor_site',c.alphabet.length,R.A.rng(SEED+batch*100000+1000000+i*109),c),ct=pt.plaintext.map(s=>F.encode(k,s));
  R.eq(ct.map(s=>s.length),R.LENGTHS);R.eq(ct.flatMap((s,j)=>ct.slice(j+1).map(t=>R.lcp(s,t))),R.PREFIX);
  let p={id:i,language:lang,alphabet:c.alphabet,plaintext:pt.plaintext,ciphertext:ct,key:ring(k),source_positions:pt.natural_positions};
  put(path.join(GEN,'answers',`${suite}_${i}.json`),p);
  for(let level of ['opening','32','64','96','full']){let q=packet(p,level==='full'?200:level),name=`${suite}_${i}_${level}`;put(path.join(GEN,'inputs',name+'.json'),q);fs.writeFileSync(path.join(GEN,'inputs',name+'.txt'),textPacket(q),{flag:'wx'});manifest.push({name,id:i,language:lang,level,known:q.known.reduce((s,x)=>s+x.length,0),input_sha256:sha(JSON.stringify(q))});}
 }
 put(path.join(OUT,suite.toUpperCase()+'_INPUTS.json'),{suite,count,seed:SEED,rows:manifest,source:'unchanged all-template char/.12; public EN1400 FI11940; fresh source/key seeds; exact tree and lengths',created_utc:new Date().toISOString()});
 for(let lang of ['en','fi']){let c=corpora[lang],A=c.alphabet.length,lm=new Float32Array(A**4),nums=[...c.text.slice(0,200000)].map(x=>c.alphabet.indexOf(x));for(let t=0;t+3<nums.length;t++)lm[((nums[t]*A+nums[t+1])*A+nums[t+2])*A+nums[t+3]]++;for(let t=0;t<lm.length;t++)lm[t]=Math.log(lm[t]+.05);let file=path.join(GEN,lang+'.f32');if(!fs.existsSync(file))fs.writeFileSync(file,Buffer.from(lm.buffer),{flag:'wx'});}
}
module.exports={corpus,ring,packet,textPacket,OPEN,SEED};if(require.main===module)make(process.argv[2],+process.argv[3]);
