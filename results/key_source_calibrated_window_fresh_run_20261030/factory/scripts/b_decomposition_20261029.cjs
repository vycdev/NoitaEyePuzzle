'use strict';
// Step93. Statistics contain no source, key fitting, or detector calls.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const ROOT=path.resolve(__dirname,'..');
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
const sum=a=>a.reduce((x,y)=>x+y,0),ids=n=>Array.from({length:n},(_,i)=>i);
function counts(s){const c=Array(83).fill(0);for(const x of s){if(!Number.isInteger(x)||x<0||x>=83)throw Error('label');c[x]++;}return c;}
function flat(s){const c=counts(s),n=s.length;return (83*sum(c.map(x=>x*x))-n*n)/n;}
function measure(S,p,which=p.components.map(x=>x.id),tables=false){
 const U=S.map((s,i)=>s.slice(p.open[i])),n=U.map(s=>s.length),N=sum(n),C=U.map(counts),c=ids(83).map(a=>sum(C.map(r=>r[a])));
 const b=(83*sum(c.map(x=>x*x))-N*N)/N,out={b};
 const contrib=c.map(x=>(x-N/83)**2/(N/83));
 if(which.includes('C1'))out.C1=sum(U.map(flat))-b;
 if(which.includes('C2')){
  out.C2=sum(contrib.slice().sort((a,b)=>b-a).slice(0,8))/b;
  const sorted=contrib.slice().sort((a,b)=>a-b);
  out.C2_gini=sum(sorted.map((x,i)=>(2*(i+1)-84)*x))/(83*sum(sorted));
 }
 if(which.includes('C3')){let lo=0,hi=0;
  for(const s of U)for(let d=2;d<=40;d++)for(let t=d;t<s.length;t++)if(s[t]===s[t-d]){if(d<=8)lo++;else hi++;}
  if(!hi)throw Error('undefined recurrence ratio');out.C3=lo/hi;
 }
 if(which.includes('C4')){
  const yes=[],no=[];S.forEach((s,i)=>{const mask=new Set(p.repeat_positions[i]);for(let t=p.open[i];t<s.length;t++)(mask.has(t)?yes:no).push(s[t]);});
  out.C4=flat(yes)/yes.length-flat(no)/no.length;
 }
 if(which.includes('C5')){const early=[],late=[];U.forEach(s=>{const k=Math.floor(s.length/2);early.push(...s.slice(0,k));late.push(...s.slice(k));});out.C5=flat(early)/early.length-flat(late)/late.length;}
 if(which.includes('C6')){
  let cross=0;for(let i=0;i<9;i++)for(let j=i+1;j<9;j++)for(let a=0;a<83;a++)cross+=2*(C[i][a]-n[i]/83)*(C[j][a]-n[j]/83);
  out.C6=83*cross/N;
 }
 if(tables){
  out.per_label=ids(83).map(a=>({label:a,count:c[a],expected:N/83,b_contribution:contrib[a]}));
  out.per_message=C.map((r,i)=>({body:i,name:p.names[i],n:n[i],row_uniform_X2:flat(U[i]),b_attribution:sum(r.map((x,a)=>(x-n[i]/83)*(c[a]-N/83)))*83/N}));
 }
 return out;
}
function main(){
 const [mode,src,dst,deadline]=process.argv.slice(2),p=JSON.parse(fs.readFileSync(ROOT+'/results/b_decomposition_20261029/PROTOCOL.json'));
 if(mode==='eye'){
  const gate=JSON.parse(fs.readFileSync(src));if(!gate.proceed.length)throw Error('pilot STOP');
  const raw=JSON.parse(fs.readFileSync(ROOT+'/data/derived/messages.json')),S=p.names.map(n=>raw.messages[n].values.slice(1));
  // Audit b first. No component or contribution table is computed on mismatch.
  const b=flat(S.flatMap((s,i)=>s.slice(p.open[i])));
  const pass=b===p.eye_b;
  fs.writeFileSync(dst,JSON.stringify({raw_reads:1,S,b,reconciliation_pass:pass,values:pass?measure(S,p,gate.proceed,true):null})+'\n',{flag:'wx'});return;
 }
 if(mode==='oracles'){
  const q=JSON.parse(fs.readFileSync(src));
  fs.writeFileSync(dst,JSON.stringify(q.map(z=>({...z,computed_b:flat(z.S.flatMap((s,i)=>s.slice(p.open[i])))})))+'\n',{flag:'wx'});return;
 }
 if(mode==='random_check'){
  const q=JSON.parse(fs.readFileSync(src));fs.writeFileSync(dst,JSON.stringify(q.map(S=>measure(S,p)))+'\n',{flag:'wx'});return;
 }
 if(mode!=='batch')throw Error('mode');
 const seen=new Set(),original=fs.readFileSync;
 fs.readFileSync=function(f,...args){if(typeof f==='string'){
  const s=path.resolve(f);if(s.includes('/scratch/')||s.endsWith('/data/derived/messages.json')||s.includes('EYE_REPEAT_MAP')||s.includes('EYE_INPUT')||s.endsWith('/MAPS.json'))throw Error('forbidden synthetic read');seen.add(s);
 }return original.call(this,f,...args);};
 const W=require('./mixing_dial_confirmation_20261029.cjs'),K=require('./mixing_dial_flatness_20261029.cjs'),E=require('./marathon8b_encoders_20261029.cjs'),D=require('./card_redteam_20261029.cjs'),R=require('./related_text_models_20261025.cjs');
 const jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');
 for(let i=0;i<jobs.length;i++){
  if(Date.now()/1000>=+deadline)throw Error('deadline');const q=jobs[i],source=W.totalEye(q.trial,.6),A=source.alphabet.length;
  const key=q.id==='S01'?E.key('S01',A,q.key_trial):K.makeKey(q.id==='m8'?8:'full',A,q.key_trial),codec=q.id==='S01'?E.codec:D.deckCodec;
  const S=source.pt.map(s=>codec(key,s));S.forEach((s,j)=>R.eq(codec(key,s,true),source.pt[j]));
  R.eq(S.map(s=>s.length),R.LENGTHS);R.eq(S.flatMap((s,j)=>S.slice(j+1).map(t=>R.lcp(s,t))),R.PREFIX);
  R.assert(S.every(s=>s.every((x,t)=>!t||x!==s[t-1])),'doubles');
  fs.writeSync(fd,JSON.stringify({...q,S,values:measure(S,p),key_hash:sha(key),source_hash:sha(source.pt),book:source.book,language:q.trial%9<3?'en':'fi',roundtrip_characters:1027,doubles:0})+'\n');
  if((i+1)%64===0)process.stderr.write(JSON.stringify({done:i+1,total:jobs.length})+'\n');
 }
 fs.closeSync(fd);fs.writeFileSync(dst+'.IO.json',JSON.stringify({files:[...seen].map(x=>path.relative(ROOT,x)),packets:jobs.length},null,2)+'\n');
}
module.exports={flat,measure};if(require.main===module)main();
