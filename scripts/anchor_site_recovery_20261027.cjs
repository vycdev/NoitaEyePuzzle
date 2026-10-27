// Fresh synthetic inputs only; historical familyfit functions remain unchanged.
'use strict';
const fs=require('fs'),path=require('path');
const F=require('./family_discrimination_20261027.cjs');
const R=require('./related_text_models_20261025.cjs');
const OUT=path.join(R.ROOT,'results/anchor_site_recovery_20261027'),GEN=path.join(OUT,'generated');
const SEED=202610272026;
function put(p,x){fs.writeFileSync(path.join(p),JSON.stringify(x)+'\n',{flag:'wx'});}
function ring(k){
 const x=new Array(83).fill(-1);let p=k.deck.indexOf(0);
 for(let i=0;i<83;i++){R.assert(x[p]<0);x[p]=i;p=k.Q[p];}R.assert(p===k.deck.indexOf(0));
 return {n:83,read:k.read.map(p=>x[p]),dest:k.target.map(p=>x[p]),phi:R.ids(83).map(c=>x[k.deck.indexOf(c)])};
}
function encode(k,pt,trace=false){
 let d=new Array(k.n);k.phi.forEach((p,c)=>d[p]=c);
 let ct=[],last=new Array(k.n).fill(-1),prev=new Array(k.n).fill(-1),dirty=new Array(k.n).fill(false),gaps=[];
 for(let t=0;t<pt.length;t++){
  let a=pt[t],v=d[k.read[a]];ct.push(v);
  if(last[v]>=0)gaps.push({a:prev[v],b:a,g:t-last[v],clean:!dirty[v],residue:(k.read[a]-k.dest[prev[v]]+k.n)%k.n});
  last[v]=t;prev[v]=a;dirty[v]=false;
  d=R.ids(k.n).map(p=>d[(p+k.n-1)%k.n]);
  let x=(k.read[a]+1)%k.n,z=k.dest[a],displaced=d[z];R.assert(v!==displaced);
  if(last[displaced]>=0)dirty[displaced]=true;
  [d[x],d[z]]=[d[z],d[x]];
 }
 return trace?{ct,gaps}:ct;
}
function plant(i,batch){
 // F.source loads only the two exact public corpus paths, never Eye inputs.
 let {c}=F.source(3000000+(i%2));
 let p=R.source(c,R.cells()[25],R.A.rng(SEED+batch*10000000+i*107));
 let k=F.key('cycle83_anchor_site',c.alphabet.length,R.A.rng(SEED+batch*10000000+1000000+i*109),c);
 let q=ring(k),ct=p.plaintext.map(pt=>F.encode(k,pt));
 R.eq(ct.map(s=>s.length),R.LENGTHS);R.eq(ct.flatMap((s,j)=>ct.slice(j+1).map(t=>R.lcp(s,t))),R.PREFIX);
 R.assert(ct.every(s=>s.every((v,t)=>!t||v!==s[t-1])));
 return {id:i,language:i%2?'fi':'en',alphabet:c.alphabet,plaintext:p.plaintext,ciphertext:ct,key:q,physical_key:k};
}
function stage1(){
 let rows=[],wrongExample=null,total=0,clean=0,dirty=0,dirtyFit=0;
 for(let i=0;i<32;i++){
  let p=plant(i,1),cc=0,dd=0,df=0;
  p.plaintext.forEach((s,j)=>{
   let r=encode(p.key,s,true);R.eq(r.ct,p.ciphertext[j]);R.eq(F.decode(p.physical_key,r.ct),s);
   r.gaps.forEach(g=>{if(g.clean){R.assert(g.residue===(g.g-1)%83);cc++;}else{dd++;df+=g.residue===(g.g-1)%83;if(!wrongExample&&g.residue!==(g.g-1)%83)wrongExample={case:i,body:j,...g};}});
  });
  total+=p.plaintext.flat().length;clean+=cc;dirty+=dd;dirtyFit+=df;
  rows.push({id:i,language:p.language,clean:cc,displaced:dd,displaced_fitting_clean_equation:df});
 }
 put(path.join(OUT,'STAGE1.json'),{cases:32,characters:total,clean,displaced:dirty,displaced_fitting_clean_equation:dirtyFit,wrong_unconditional_example:wrongExample,rows});
}
function make(batch,count){
 const packets=[];
 for(let i=0;i<count;i++)packets.push(plant(i,batch));
 put(path.join(GEN,`plants_${batch}.json`),packets);
}
function nullpacket(random){
 const ct=R.LENGTHS.map(()=>[]),pair=[];let at=0;for(let i=0;i<9;i++)for(let j=i+1;j<9;j++)pair.push([i,j,R.PREFIX[at++]]);
 for(let t=0;t<Math.max(...R.LENGTHS);t++){
  let parent=R.ids(9),find=a=>parent[a]===a?a:(parent[a]=find(parent[a]));
  for(let [i,j,cp]of pair)if(cp>t)parent[find(i)]=find(j);
  let groups=new Map();for(let i=0;i<9;i++)if(t<R.LENGTHS[i]){let q=find(i);if(!groups.has(q))groups.set(q,[]);groups.get(q).push(i);}
  for(let group of groups.values()){
   let forbidden=new Set(group.map(i=>ct[i][t-1]));
   for(let [i,j,cp]of pair)if(cp===t){if(group.includes(i)&&ct[j].length>t)forbidden.add(ct[j][t]);if(group.includes(j)&&ct[i].length>t)forbidden.add(ct[i][t]);}
   let eligible=R.ids(83).filter(c=>!forbidden.has(c)),v=eligible[random.below(eligible.length)];for(let i of group)ct[i].push(v);
  }
 }
 R.eq(ct.flatMap((s,j)=>ct.slice(j+1).map(t=>R.lcp(s,t))),R.PREFIX);R.assert(ct.every(s=>s.every((v,t)=>!t||v!==s[t-1])));return ct;
}
function ciphertextSuite(batch){
 const truth=[],inputs=[];const dir=path.join(GEN,`cipher_${batch}`);fs.mkdirSync(dir,{recursive:false});
 for(let i=0;i<8;i++){
  let p=plant(i,batch),{c}=F.source(3000000+(i%2));
  for(let family of ['anchor','no_double','generic_anchor','free_cycle']){
   let ct,k=null;
   if(family==='anchor'){ct=p.ciphertext;k=p.key;}
   else if(family==='no_double')ct=nullpacket(R.A.rng(SEED+batch*10000000+2000000+i*113));
   else {let f=family==='generic_anchor'?'generic_anchor_site':'cycle83_swap1_100';
    let q=F.key(f,c.alphabet.length,R.A.rng(SEED+batch*10000000+(family==='generic_anchor'?3000000:4000000)+i*127),c);ct=p.plaintext.map(s=>F.encode(q,s));
    R.eq(ct.flatMap((s,j)=>ct.slice(j+1).map(t=>R.lcp(s,t))),R.PREFIX);R.assert(ct.every(s=>s.every((v,t)=>!t||v!==s[t-1])));
   }
   let stem=`${family}_${i}`,file=path.join(dir,stem+'.json');put(file,{A:c.alphabet.length,ciphertext:ct});
   truth.push({stem,id:i,family,language:p.language,plaintext:family==='no_double'?null:p.plaintext,key:k});
   inputs.push({stem,id:i,family,language:p.language,path:file});
  }
 }
 put(path.join(GEN,`cipher_truth_${batch}.json`),truth);put(path.join(OUT,`CIPHER_INPUTS_${batch}.json`),inputs);
}
module.exports={ring,encode,plant};
if(require.main===module){if(process.argv[2]==='stage1')stage1();else if(process.argv[2]==='plants')make(+process.argv[3],+process.argv[4]);else if(process.argv[2]==='cipher')ciphertextSuite(+process.argv[3]);}
