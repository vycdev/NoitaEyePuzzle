'use strict';
// Task 95 only. Historical modules are imported without invoking their CLIs.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const ROOT=path.resolve(__dirname,'../..'),seen=new Set(),original=fs.readFileSync;
fs.readFileSync=function(p,...args){if(typeof p==='string'){
 const s=path.resolve(p);
 if(s.includes('/scratch/')||s.endsWith('/data/derived/messages.json')||s.includes('EYE_REPEAT_MAP')||s.includes('EYE_INPUT')||s.endsWith('/MAPS.json')||s.endsWith('/Eye.json'))throw Error('Forbidden input '+s);
 seen.add(s);
}return original.call(this,p,...args);};
const R=require(ROOT+'/scripts/related_text_models_20261025.cjs');
const W=require(ROOT+'/scripts/mixing_dial_confirmation_20261029.cjs');
const K=require(ROOT+'/scripts/mixing_dial_flatness_20261029.cjs');
const Q=require(ROOT+'/scripts/s2_robust_null_20261029.cjs');
const D=require(ROOT+'/scripts/marathon8b_detector_20261029.cjs');
const C=require(ROOT+'/scripts/card_redteam_20261029.cjs');
const ids=R.ids,mod=(x,n=83)=>(x%n+n)%n,sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
const compose=(p,q)=>q.map(x=>p[x]);
function inverse(p){let z=[];p.forEach((x,i)=>z[x]=i);return z;}
function mix(r,mean,unit=1){const x=mean/unit,b=Math.floor(x);return unit*(b+(r.below(1000000000)<Math.round((x-b)*1000000000)));}
function shape(id,r,target){
 const p=ids(83);
 if(id==='C3'){
  const n=mix(r,target,3),s=R.sample(ids(83),n,r);
  for(let i=0;i<n;i+=3){p[s[i]]=s[i+1];p[s[i+1]]=s[i+2];p[s[i+2]]=s[i];}
 }else if(id==='BR'){
  const n=mix(r,target),start=r.below(83),step=1+r.below(n-1);
  for(let j=0;j<n;j++)p[mod(start+j)]=mod(start+(j+step)%n);
 }else if(id==='AT'){
  const n=mix(r,target,2)/2,phase=r.below(83),edges=R.sample(ids(41),n,r);
  for(const e of edges){const a=mod(phase+2*e),b=mod(a+1);[p[a],p[b]]=[p[b],p[a]];}
 }else if(id==='BX'){
  const n=5+r.below(12),start=r.below(83);
  for(let j=0;j<n;j++){let a=mod(start+j),b=mod(start+n+j);[p[a],p[b]]=[p[b],p[a]];}
 }else if(id==='CC'){
  function move(){const z=ids(83),s=R.sample(ids(83),5,r);s.forEach((a,j)=>z[a]=s[(j+1)%5]);return z;}
  const x=move(),y=move();return compose(compose(x,y),compose(inverse(x),inverse(y)));
 }else throw Error('shape '+id);
 return p;
}
function key(id,A,trial,target){
 const idx=['C3','BR','AT','LC','CH8','CH9','RG','CC','PS','TA','RB','BX'].indexOf(id);
 const r=R.A.rng(95000000+trial*197+idx*1000003);
 // The step90 factory supplies the unchanged common-cycle/read-bank prior.
 const base=K.makeKey(16,A,trial),inv=inverse(base.S);
 const k={id,A,deck:base.deck,read:base.read,S:base.S};
 if(['C3','BR','AT','CC','BX'].includes(id)){
  k.actions=[];k.displaced=[];k.attempts=[];
  for(let a=0;a<A;a++){
   // Hold the randomized size fixed through rejection: legality cannot bias
   // the intended adjacent-size mixture's support count.
   let fixedTarget=target;
   if(['C3','BR','AT'].includes(id))fixedTarget=mix(r,target,id==='C3'?3:id==='AT'?2:1);
   let t,u,n=0;do{R.assert(++n<=10000,'shape rejection');t=shape(id,r,fixedTarget);u=t.map(x=>base.S[x]);}
   while(base.read.some(q=>u[q]===base.read[a]));
   k.actions.push(u);k.displaced.push(t.filter((x,i)=>x!==i).length);k.attempts.push(n);
  }
 }else if(id==='LC'){k.T=base.actions.map(u=>u.map(x=>inv[x]));}
 else if(id==='RG'){
  k.tables=[base.actions,[]];
  for(let a=0;a<A;a++){
   let u,n=0;do{R.assert(++n<=10000,'regime rejection');let t=ids(83);
    for(let j=0;j<16;j++){let x=r.below(83),y=r.below(82);if(y>=x)y++;[t[x],t[y]]=[t[y],t[x]];}u=t.map(x=>base.S[x]);
   }while(base.read.some(q=>u[q]===base.read[a]));k.tables[1].push(u);
  }
 }else{
  // These are finite state bank encoders, with no evolving 83-card deck.
  k.L=base.deck;k.order=base.read.concat(ids(83).filter(x=>!base.read.includes(x)));
  k.weights=ids(A).map(()=>1+r.below(82));k.h=r.below(83);
  if(id==='CH8')k.charts=ids(A).map(()=>R.shuffle(ids(83),r));
  if(id==='PS')k.directives=ids(A).map(()=>r.below(16));
  if(id==='TA'){k.periods=[7,11,13];k.incs=k.periods.map(p=>ids(A).map(()=>r.below(p)));k.phases=k.periods.map(p=>r.below(p));k.amps=[11,17,23];}
  if(id==='RB')k.taps=ids(A).map(()=>r.below(83));
 }
 return k;
}
function codec(k,input,decode=false,stats={repairs:0}){
 const {id,A}=k;let deck=k.deck.slice(),prev=-1,h=k.h??0,last=0,second=0,regime=0,stack=[],phases=(k.phases??[]).slice(),ring=Array(7).fill(0),tick=0,out=[];
 for(const value of input){
  let bank;
  if(k.actions||id==='RG'||id==='LC')bank=k.read.map(p=>deck[p]);
  else{
   let order=k.order.slice(),shift=h;
   if(id==='CH8')order=order.map(x=>k.charts[last][x]);
   else if(id==='CH9')shift+=7*last+11*second;
   else if(id==='PS'){
    // Successive imposition folds split at a directive-dependent leaf and
    // reverse alternate signatures. The stack is plaintext push/pop state.
    for(const z of stack){let cut=1+(z*5)%82;order=order.slice(cut).reverse().concat(order.slice(0,cut));}
   }else if(id==='TA')shift+=Math.round(phases.reduce((s,x,j)=>s+k.amps[j]*Math.sin(2*Math.PI*x/k.periods[j]),0));
   else if(id==='RB')shift+=ring[tick%7]+3*ring[(tick+3)%7];
   else throw Error('nondeck '+id);
   const raw=order.map(x=>k.L[mod(x+shift)]);
   if(raw.slice(0,A).includes(prev))stats.repairs++;
   bank=raw.filter(x=>x!==prev).slice(0,A);
  }
  R.assert(new Set(bank).size===A,'noninjective bank');
  const a=decode?bank.indexOf(value):value;R.assert(a>=0&&a<A,'decoder bank '+id);
  const y=bank[a];R.assert(y!==prev,'double '+id);out.push(decode?a:y);
  if(k.actions)deck=k.actions[a].map(x=>deck[x]);
  else if(id==='RG'){deck=k.tables[regime][a].map(x=>deck[x]);if(a===A-1)regime^=1;}
  else if(id==='LC'){
   // Literal left composition: faces are permuted by T_a, sites by S.
   let next=k.S.map(x=>k.T[a][deck[x]]);
   if(k.read.some(p=>next[p]===y)){
    stats.repairs++;let q=1;while(k.read.some(p=>next[mod(p+q)]===y))q++;
    next=ids(83).map(p=>next[mod(p+q)]);
   }deck=next;
  }else{
   h=mod(h+k.weights[a]);
   if(id==='PS'){if(a===A-1)stack.pop();else{stack.push(k.directives[a]);if(stack.length>8)stack.shift();}}
   if(id==='TA')phases=phases.map((x,j)=>mod(x+k.incs[j][a],k.periods[j]));
   if(id==='RB'){ring[tick%7]=mod(ring[(tick+6)%7]+k.taps[a]);tick++;}
  }
  second=last;last=a;prev=y;
 }
 return out;
}
function packet(q,target){
 const p=W.totalEye(q.trial,.6),k=key(q.id,p.alphabet.length,q.trial,target),stats={repairs:0};
 const S=p.pt.map(s=>codec(k,s,false,stats));
 S.forEach((s,i)=>R.eq(codec(k,s,true),p.pt[i]));
 R.eq(S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX);
 return {...q,S,H:D.detect(S).canonical,values:Q.measure(S),book:p.book,language:q.trial%9<3?'en':'fi',source_hash:sha(p.pt),key_hash:sha(k),roundtrip_characters:1027,doubles:0,repairs:stats.repairs,displaced:k.displaced??null};
}
function oracle(spec){
 const lines=fs.readFileSync(spec.packets,'utf8').trim().split('\n'),selected=lines.filter(x=>JSON.parse(x).law==='m16').slice(0,4),checks=[],displaced=[];
 R.assert(selected.length===4,'missing oracles');
 for(const line of selected){
  const p=JSON.parse(line),q={law:p.law,trial:p.trial,key_trial:p.key_trial,arm:p.arm,stage:p.stage};
  const z=Q.packet(q),actual={...z,H:D.detect(z.S).canonical};
  R.assert(JSON.stringify(actual)===line,'step92 packet byte mismatch');R.eq(Q.measure(p.S),p.values);
  const src=W.totalEye(p.trial,.6),k=K.makeKey(16,src.alphabet.length,p.key_trial),inv=inverse(k.S);
  R.eq(sha(k),p.key_hash);
  const ds=k.actions.map(u=>u.map(x=>inv[x]).filter((x,i)=>x!==i).length);displaced.push(...ds);
  checks.push({trial:p.trial,complete_packet_line_byte_exact:true,all_S2_fields_exact:true,key_hash_exact:true,displaced:ds,S2:p.values.S2});
 }
 return {pass:true,checks,calibration:{method:'Empirical T=S^-1 U supports from the four saved step92 m16 oracle keys; no fresh reference key or plant.',letters:displaced.length,sum:displaced.reduce((a,b)=>a+b,0),mean:displaced.reduce((a,b)=>a+b,0)/displaced.length,values:displaced}};
}
function main(){
 const [mode,src,dst,deadline]=process.argv.slice(2),spec=JSON.parse(fs.readFileSync(src));
 if(mode==='oracle')fs.writeFileSync(dst,JSON.stringify(oracle(spec),null,2)+'\n',{flag:'wx'});
 else if(mode==='batch'){
  const fd=fs.openSync(dst,'wx');let i=0;
  for(const q of spec.jobs){R.assert(Date.now()/1000<+deadline,'deadline');fs.writeSync(fd,JSON.stringify(packet(q,spec.target))+'\n');if(++i%32===0)process.stderr.write(JSON.stringify({done:i,total:spec.jobs.length})+'\n');}
  fs.closeSync(fd);
 }else throw Error('mode');
 fs.writeFileSync(dst+'.IO.json',JSON.stringify({files:[...seen].sort(),synthetic_only:true},null,2)+'\n',{flag:'wx'});
}
module.exports={key,codec,shape,packet,inverse};if(require.main===module)main();
