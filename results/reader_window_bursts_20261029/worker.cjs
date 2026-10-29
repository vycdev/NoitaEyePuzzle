'use strict';
// One serial synthetic worker. Published reader/guard engine is imported unchanged.
const fs=require('fs'),path=require('path'),crypto=require('crypto'),vm=require('vm');
const OUT=__dirname,ROOT=path.resolve(OUT,'../..'),GEN=path.join(OUT,'generated');
const ids=n=>Array.from({length:n},(_,i)=>i),eq=(a,b)=>{if(JSON.stringify(a)!==JSON.stringify(b))throw Error('mismatch');};
const sha=x=>crypto.createHash('sha256').update(typeof x==='string'?x:JSON.stringify(x)).digest('hex');
const allowed=[
 'results/lf_family_joint_card_20261029/encoders.cjs',
 'results/marathon18_late_resync_20261029/encoders.cjs',
 'results/sparse_delay_chart_20261029/encoders.cjs',
 'results/marathon18_late_resync_20261029/tc109.cjs',
 'scripts/mixing_dial_flatness_20261029.cjs','scripts/family_discrimination_20261027.cjs',
 'results/near_class_replication_20261025/generated/sources/pg1400.txt',
 'results/near_class_replication_20261025/generated/sources/pg11940.txt'];
const seen=new Set(),original=fs.readFileSync,aset=new Set(allowed.map(p=>path.join(ROOT,p)));
fs.readFileSync=function(p,...args){if(typeof p==='string'){const s=path.resolve(p);if(!s.startsWith(OUT+path.sep)&&!aset.has(s))throw Error('UNDECLARED '+s);seen.add(s);}return original.call(this,p,...args);};
const E=require('../lf_family_joint_card_20261029/encoders.cjs');
function rng(seed){let x=seed>>>0;return {below(n){x=(x+0x6d2b79f5)>>>0;let z=x;z=Math.imul(z^(z>>>15),z|1);z^=z+Math.imul(z^(z>>>7),z|61);return Math.floor(((z^(z>>>14))>>>0)/4294967296*n);}};}
function tagged(...tags){return rng(crypto.createHash('sha256').update(JSON.stringify(tags)).digest().readUInt32LE(0));}
function shuffle(a,r){a=a.slice();for(let i=a.length-1;i>0;i--){let j=r.below(i+1);[a[i],a[j]]=[a[j],a[i]];}return a;}
const R={ids,shuffle,sample:(a,n,r)=>shuffle(a,r).slice(0,n),eq,assert:(x,m)=>{if(!x)throw Error(m);},A:{rng}};
function extract(file,start,end){const t=fs.readFileSync(path.join(ROOT,file),'utf8');return t.slice(t.indexOf(start),t.indexOf(end,t.indexOf(start)));}
// Execute the published TC109 function, with its only consumed base field read.
// The base read is the first shuffle in the published cyclebase/mixing factory.
const tcfn=extract('results/marathon18_late_resync_20261029/tc109.cjs','function makeKey(','\nfunction codec(');
const tcRand=(...tags)=>tagged(109000000,...tags);
const fastK={makeKey:(m,A,trial)=>({read:shuffle(ids(83),rng(202610290543+400000000+trial*109)).slice(0,A)})};
function factory(K){const ctx={R,K,ids,rand:tcRand,shuffle};vm.createContext(ctx);vm.runInContext(tcfn+'\nthis.makeKey=makeKey;',ctx);return ctx.makeKey;}
const baseKey=factory(fastK);
function fullFactory(){
 const c1={R,...R};vm.createContext(c1);vm.runInContext(extract('scripts/family_discrimination_20261027.cjs','function cyclebase(','\nfunction encode(')+'\nthis.F={key};',c1);
 const c2={R,F:c1.F};vm.createContext(c2);vm.runInContext(extract('scripts/mixing_dial_flatness_20261029.cjs','function makeKey(','\nfunction repeatMask(')+'\nthis.K={makeKey};',c2);return factory(c2.K);
}
const books=[{language:'en',book:1400,path:allowed[6],alphabet:'ABCDEFGHIJKLMNOPQRSTUVWXYZ '},{language:'fi',book:11940,path:allowed[7],alphabet:'ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÅ '}].map(b=>{
 const raw=fs.readFileSync(path.join(ROOT,b.path)),hash=sha(raw.toString('utf8'));
 let text=raw.toString('utf8'),a=text.search(/\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG[^\n]*\n/i);if(a>=0)text=text.slice(a+text.slice(a).indexOf('\n')+1);a=text.search(/\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG/i);if(a>=0)text=text.slice(0,a);
 text=text.toUpperCase().replace(b.language==='en'?/[^A-Z]+/g:/[^A-ZÄÖÅ]+/g,' ').trim();return {...b,text,bytes:raw.length,sha256:crypto.createHash('sha256').update(raw).digest('hex')};
});
const readers=['LF4','LF3','K0'],cells=['k0','k1','k2','k3','k4','fixed2','free_text'];
const TARGET='='.repeat(24)+'!'.repeat(4)+'='.repeat(4)+'!'.repeat(4)+'='.repeat(13);
function counters(mask,opening=24){
 const bursts=[];for(let t=opening;t<mask.length;){if(mask[t]==='='){t++;continue;}let j=t;while(j<mask.length&&mask[j]==='!')j++;if(t>0&&mask[t-1]==='='&&j<mask.length&&mask[j]==='=')bursts.push(j-t);t=j;}
 let run=0,max=0;for(let t=opening;t<mask.length;t++){run=mask[t]==='='?run+1:0;max=Math.max(max,run);}
 const fork=mask.indexOf('!',opening);let rr=0,ret=0;for(let t=fork<0?mask.length:fork+1;t<mask.length;t++){rr=mask[t]==='='?rr+1:0;ret=Math.max(ret,rr);}
 return {exact_mask:mask===TARGET,any13:max>=13,return13:ret>=13,max_equal_postopening:max,max_equal_return:ret,bursts};
}
function independent(k,pt){
 const N=k.deck.length,A=k.read.length,spare=ids(N).find(p=>!k.read.includes(p));let loc=ids(N).map(v=>k.deck.indexOf(v)),last=-1,h=Array(k.id==='K0'?0:k.H).fill(0),out=[];
 const IU=k.actions.map(u=>ids(N).map(p=>u.indexOf(p)));
 for(const a of pt){const r=k.id==='K0'?a:((h.reduce((x,y)=>x+y,0)-a)%A+A)%A;let site=k.read[r];if(last>=0&&loc[last]===site)site=spare;const face=loc.indexOf(site);out.push(face);last=face;loc=loc.map(p=>IU[a][p]);if(h.length)h=h.slice(1).concat(a);}
 return out;
}
function tracePrediction(k,p,q,L,V,probeR){
 const n=k.deck.length,A=k.read.length,e=ids(n).find(v=>!k.read.includes(v));let hl=Array(k.id==='K0'?0:k.H).fill(0),hr=hl.slice(),ds=[],rawInfluence=[],sups=[],cal=null;
 function site(h,a){return k.read[k.id==='K0'?a:((h.reduce((x,y)=>x+y,0)-a)%A+A)%A];}
 const probeTick=24+probeR.below(25),probeLetter=probeR.below(A);
 for(let t=0;t<p.length;t++){
  const sl=t?L.states[t-1]:{D:k.deck,last:-1},sr=t?V.states[t-1]:{D:k.deck,last:-1},ID=ids(n).map(v=>sl.D.indexOf(v)),delta=sr.D.map(v=>ID[v]);
  const vl=sl.last<0?-1:ID[sl.last],vr=sr.last<0?-1:ID[sr.last];
  function prediction(a,b){const l=site(hl,a),r=site(hr,b);return (l===vl?e:l)===(delta[r]===vr?delta[e]:delta[r]);}
  if(prediction(p[t],q[t])!==(L.out[t]===V.out[t]))throw Error('equality law');
  ds.push((q[t]-p[t]+A)%A);const w=k.id==='K0'?1:k.H+1,rho=k.id==='K0'?ds[t]:(-ds[t]+ds.slice(Math.max(0,t-w+1),t).reduce((x,y)=>x+y,0)+A)%A;
  if((k.read.indexOf(site(hr,q[t]))-k.read.indexOf(site(hl,p[t]))+A)%A!==rho)throw Error('reader influence');
  rawInfluence.push(+(rho!==0));
  if(t===probeTick){let m=0;for(let a=0;a<A;a++)m+=prediction(a,a);const ql=site(hl,probeLetter),qr=site(hr,probeLetter),fl=sl.D[ql]===sl.last?sl.D[e]:sl.D[ql],fr=sr.D[qr]===sr.last?sr.D[e]:sr.D[qr];const success=fl===fr;if(success!==prediction(probeLetter,probeLetter))throw Error('probe physical law');cal={m,A,success};}
  if(k.id!=='K0'){hl=hl.slice(1).concat(p[t]);hr=hr.slice(1).concat(q[t]);}
  const supp=L.states[t].D.filter((v,j)=>v!==V.states[t].D[j]).length;
  if(supp>Math.min(n,32*ds.filter(x=>x!==0).length))throw Error('TC8 support bound');
  if(ds[t]===0&&t&&supp!==sups[t-1])throw Error('support common conjugacy');sups.push(supp);
 }
 return {reader_unequal:rawInfluence.join(''),supports:[24,25,28,29,32,33,36,37,49].map(t=>[t,sups[t-1]]),calibration:cal};
}
function runPair(k,p,q,probeR,verify){
 const eng=E.engine(k),L=eng.codec(p,false,true),V=eng.codec(q,false,true);eq(eng.codec(L.out,true).out,p);eq(eng.codec(V.out,true).out,q);
 if(verify){eq(independent(k,p),L.out);eq(independent(k,q),V.out);}
 const z=tracePrediction(k,p,q,L,V,probeR),mask=L.out.map((v,j)=>v===V.out[j]?'=':'!').join('');
 return {mask,...counters(mask),...z,guards:L.guards+V.guards,...(verify?{key:k,pt:[p,q],ct:[L.out,V.out]}:{})};
}
function main(){
 const [stage,nArg,namespaceArg]=process.argv.slice(2),n=+nArg,namespace=+namespaceArg,mode=stage==='pilot'?'pilot':'main';
 const dst=path.join(GEN,mode+'.jsonl'),fd=fs.openSync(dst,'wx'),begin=Date.now();fs.appendFileSync(path.join(OUT,'CLOCK.jsonl'),JSON.stringify({stage:stage+' before synthetic draw',utc:new Date(begin).toISOString(),charged_seconds:(begin-Date.parse('2026-10-29T21:46:39Z'))/1000})+'\n');let pairs=0,ticks=0,controls=[];
 const f=fullFactory();for(let j=0;j<8;j++){const trial=namespace+j,A=j%2?30:27,q={m:16,level:3,c:.015673386,trial};eq(baseKey(q,A),f(q,A));}
 for(let i=0;i<n;i++){
  if(Date.now()>=Date.parse('2026-10-30T01:01:39Z'))throw Error('research reserve deadline');
  const trial=namespace+i,b=books[i%2],A=b.alphabet.length,sr=tagged(namespace,'source',trial),start=sr.below(b.text.length-49+1),p=Array.from(b.text.slice(start,start+49),c=>b.alphabet.indexOf(c)),base=baseKey({m:16,level:3,c:.015673386,trial},A);
  const ks=readers.map(id=>E.key(id,base,trial));
  for(const cell of cells){
   const er=tagged(namespace,'edits',trial,cell),q=p.slice();let edits=[];
   if(cell==='free_text'){const pos=er.below(b.text.length-25+1);q.splice(24,25,...Array.from(b.text.slice(pos,pos+25),c=>b.alphabet.indexOf(c)));edits=ids(25).filter(j=>p[j+24]!==q[j+24]).map(j=>j+25);}
   else{const pos=cell==='fixed2'?[24,32]:shuffle(ids(25).map(j=>j+24),er).slice(0,+cell.slice(1));for(const t of pos){let v=er.below(A-1);if(v>=q[t])v++;q[t]=v;edits.push(t+1);}edits.sort((a,b)=>a-b);}
   for(const k of ks){
    const verify=i<8,z=runPair(k,p,q,tagged(namespace,'probe',trial,cell,k.id),verify),row={reader:k.id,cell,trial,language:b.language,book:b.book,source_start:start,edits,source_hash:sha([p,q]),key_hash:sha(k),...z};
    fs.writeSync(fd,JSON.stringify(row)+'\n');pairs++;ticks+=98;
    if(i===0&&cell==='k2'){
     // Explicitly artificial output-only measurement controls, never cipher evidence.
     const planted=counters(TARGET),broken=counters(TARGET.slice(0,40)+'!'+TARGET.slice(41));
     if(!planted.exact_mask||!planted.any13||JSON.stringify(planted.bursts)!=='[4,4]'||broken.exact_mask||broken.any13)throw Error('mask controls');controls.push({reader:k.id,planted,broken});
    }
   }
  }
  if((i+1)%64===0)process.stdout.write(JSON.stringify({stage,done:i+1,n,pairs,seconds:(Date.now()-begin)/1000})+'\n');
 }
 fs.closeSync(fd);const receipt={stage,n,namespace,pairs,ticks,seconds:(Date.now()-begin)/1000,factory_equivalence_cases:8,output_controls:controls,books:books.map(({text,...b})=>({...b,normalized_length:text.length})),inputs:[...seen].sort().map(p=>({path:path.relative(ROOT,p),sha256:crypto.createHash('sha256').update(original.call(fs,p)).digest('hex')}))};
 fs.writeFileSync(path.join(OUT,mode.toUpperCase()+'_WORKER.json'),JSON.stringify(receipt,null,2)+'\n',{flag:'wx'});process.stdout.write(JSON.stringify(receipt)+'\n');
}
module.exports={counters,TARGET};if(require.main===module)main();
