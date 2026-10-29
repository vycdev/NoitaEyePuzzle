'use strict';
// No research target read outside the explicitly gated eye mode.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const ROOT=path.resolve(__dirname,'..'),seen=new Set(),read=fs.readFileSync;
fs.readFileSync=function(p,...args){if(typeof p==='string'){
 const s=path.resolve(p);
 if(s.includes('/scratch/'))throw Error('forbidden scratch read');
 if(process.argv[2]!=='eye'&&(s.endsWith('/data/derived/messages.json')||s.includes('EYE_REPEAT_MAP')||s.includes('EYE_INPUT')||s.endsWith('/MAPS.json')))throw Error('forbidden target read');
 seen.add(s);
}return read.call(this,p,...args);};
const R=require('./related_text_models_20261025.cjs'),C=require('./card_redteam_20261029.cjs');
const MC=require('./map_continuity_20261029.cjs');
let P,B,W,K,E;
function synthetic(){
 if(P)return;
 P=require('./fingerprint_catalogue_20261029.cjs');B=require('./repetition_structure_20261029.cjs');
 W=require('./mixing_dial_confirmation_20261029.cjs');K=require('./mixing_dial_flatness_20261029.cjs');
 E=require('./marathon7_encoders_20261029.cjs');
}
const OPEN=require('./idea_marathon_5_20261028.cjs').OPEN;
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');

// Exact dose-zero P.source algorithm, with only the substitution threshold
// parameterized. The rate12 oracle checks equality with the imported sampler.
function substitutionSource(trial,rate){
 synthetic();
 const b=B.load()[trial%9],r=R.A.rng(202610292314+300000000+trial*107),A=b.alphabet.length;
 const start=r.below(b.text.length-400),base=Array.from(b.text.slice(start,start+400),x=>b.alphabet.indexOf(x));
 const pt=R.LENGTHS.map(n=>base.slice(0,n)),pair=R.ids(9).map(()=>Array(9).fill(0));let k=0;
 for(let i=0;i<9;i++)for(let j=i+1;j<9;j++)pair[i][j]=pair[j][i]=R.PREFIX[k++];
 for(let t=0;t<=24;t++){
  const seen=new Set();for(let i=0;i<9;i++)if(!seen.has(i)){
   const parent=R.ids(9).filter(j=>j===i||pair[i][j]>=t);parent.forEach(j=>seen.add(j));
   const groups=[],done=new Set();for(let a of parent)if(!done.has(a)){
    const g=parent.filter(j=>j===a||pair[a][j]>t);g.forEach(j=>done.add(j));groups.push(g);
   }
   if(groups.length>1){const letters=R.sample(R.ids(A),groups.length,r);groups.forEach((g,q)=>g.forEach(j=>pt[j][t]=letters[q]));}
   else if(parent.length>1){const v=pt[parent[0]][t];parent.forEach(j=>pt[j][t]=v);}
  }
 }
 for(let i=0;i<9;i++)for(let t=OPEN[i]+1;t<pt[i].length;t++)if(r.below(100)<rate){let a=r.below(A-1);if(a>=pt[i][t])a++;pt[i][t]=a;}
 R.eq(pt.flatMap((s,i)=>pt.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX);
 return {pt,book:{id:b.book,language:b.language,start},alphabet:b.alphabet};
}
function source(trial,arm){
 synthetic();
 let p;
 if(arm==='A')p=W.totalEye(trial,.6);
 else if(arm==='B')p={...P.source(trial,0),alphabet:B.load()[trial%9].alphabet};
 else if(arm==='C'){
  p={...P.source(trial,0),alphabet:B.load()[trial%9].alphabet};const b=B.load()[trial%9];
  // At EVERY tree split, each child receives an independent natural suffix.
  // The fork character alone is conditioned to the original distinct labels.
  // Descendants share this draw until their own next split, then redraw.
  const r=R.A.rng(202610290860+600000000+trial*163),starts=[],pair=R.ids(9).map(()=>Array(9).fill(0));let k=0;
  for(let i=0;i<9;i++)for(let j=i+1;j<9;j++)pair[i][j]=pair[j][i]=R.PREFIX[k++];
  const skeleton=p.pt.map(s=>s.slice());
  for(let t=0;t<=24;t++){
   const done=new Set();for(let i=0;i<9;i++)if(!done.has(i)){
    const parent=R.ids(9).filter(j=>j===i||pair[i][j]>=t);parent.forEach(j=>done.add(j));
    const groups=[],seen=new Set();for(const a of parent)if(!seen.has(a)){
     const g=parent.filter(j=>j===a||pair[a][j]>t);g.forEach(j=>seen.add(j));groups.push(g);
    }
    if(groups.length<=1)continue;
    for(const g of groups){
     const n=Math.max(...g.map(j=>p.pt[j].length))-t-1,start=r.below(b.text.length-n);
     const tokens=Array.from(b.text.slice(start,start+n),x=>b.alphabet.indexOf(x));starts.push({at:t,members:g,start});
     for(const j of g){p.pt[j][t]=skeleton[j][t];p.pt[j].splice(t+1,p.pt[j].length-t-1,...tokens.slice(0,p.pt[j].length-t-1));}
    }
   }
  }p.independent_starts=starts;
 }else if(arm==='D'){
  p=substitutionSource(trial,30);const a=W.totalEye(trial,.6);
  for(const e of a.events)p.pt[e.body].splice(e.at,e.tokens.length,...e.tokens);
  p.events=a.events;
 }else throw Error('arm');
 R.eq(p.pt.map(s=>s.length),R.LENGTHS);R.eq(p.pt.flatMap((s,i)=>p.pt.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX);
 return p;
}
function score(S,keep=['S2','C1','C2']){
 const z=MC.rejoins(S);let early=0,middle=0,late=0,reconverging=0,returns=0;
 const rows=z.rows.map(p=>{
  const distances=[];for(let t=p.start;t<p.end;t++)if(S[p.i][t]===S[p.j][t])distances.push(t-p.divergence);
  early+=distances.filter(d=>d<8).length;middle+=distances.filter(d=>d>=8&&d<16).length;late+=distances.filter(d=>d>=16).length;
  if(distances.some(d=>d>4)){reconverging++;returns+=p.count;}
  return {...p,distances};
 });
 return {S2:z.S2,C1:keep.includes('C1')&&early?(late/17)/(early/7):null,C2:keep.includes('C2')&&reconverging?returns/reconverging:null,early,middle,late,reconverging,rows};
}
function packet(q){
 const p=source(q.trial,q.arm),key=q.law==='T_v2'?E.makeKey('T01',p.alphabet.length,q.key_trial):K.makeKey(q.law==='full'?'full':Number(q.law.slice(1)),p.alphabet.length,q.key_trial);
 const codec=q.law==='T_v2'?C.trackerCodec:C.deckCodec,S=p.pt.map(s=>codec(key,s));
 for(let i=0;i<9;i++){
  R.eq(codec(key,S[i],true),p.pt[i]);R.assert(S[i].every((x,t)=>!t||x!==S[i][t-1]),'double');
 }
 R.eq(S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX);
 // Unchanged iteration58 detector, retained as a descriptive audit only.
 const H=C.detect({S}).H;
 return {...q,S,values:score(S),detected_passages:H.length,key_hash:sha(key),source_hash:sha(p.pt),book:p.book,language:q.trial%9<3?'en':'fi',roundtrip_characters:1027,doubles:0};
}
function oracles(){
 const a=[0,1,...R.ids(32).map(x=>x+2)],b=[0,82,...a.slice(2)];R.eq(score([a,b]).S2,32);
 const r=R.A.rng(202610290861);let hits=0;
 for(let k=0;k<4096;k++){const rel=R.shuffle(R.ids(83),r);hits+=score([a,[0,82,...a.slice(2).map(x=>rel[x])]]).S2;}
 R.assert(Math.abs(hits-4096*32/83)<6*Math.sqrt(4096*32/83),'random relation chance');
 const S=R.ids(83).map(x=>(x+1)%83),T0=R.ids(83),T1=R.ids(83);
 for(let x=50;x<=64;x+=2)[T0[x],T0[x+1]]=[T0[x+1],T0[x]];
 for(let x of [2,50,52,54,56,58,60,62])[T1[x],T1[x+1]]=[T1[x+1],T1[x]];
 const key={family:'near_class',deck:R.ids(83),read:[0,40],actions:[T0.map(x=>S[x]),T1.map(x=>S[x])]};
 const pt=[Array(34).fill(0),[0,1,...Array(32).fill(0)]],ct=pt.map(s=>C.deckCodec(key,s));
 ct.forEach((s,i)=>R.eq(C.deckCodec(key,s,true),pt[i]));const v=score(ct);
 // At d=1 outputs1/41 differ. The distinct low swap(2,3) affects
 // outputs t=4,5 only; all other t=2..33 agree: 32-2=30 returns.
 R.eq(v.S2,30);R.eq(v.rows[0].distances,R.ids(32).map(x=>x+1).filter(x=>x!==3&&x!==4));
 for(let t=0;t<16;t++)R.eq(substitutionSource(86000000+t,12).pt,P.source(86000000+t,0).pt);
 const old=ROOT+'/results/map_continuity_20261029/generated/A_packets.jsonl';let replay=0;
 if(fs.existsSync(old))for(const line of fs.readFileSync(old,'utf8').trim().split('\n')){
  const p=JSON.parse(line);R.eq(score(p.S).S2,p.values.S2);replay++;
 }
 R.assert(replay===192,'step83 PilotA oracle unavailable or incomplete');
 return {identical_after_divergence:32,random_relation:{n:4096,opportunities:4096*32,hits,expected:4096*32/83},m8_one_substitution:{hand_expected:30,actual:v.S2,divergence:1,nonreturns:[3,4],plaintext:pt,ciphertext:ct,key},source_rate12_exact_replays:16,step83_PilotA_exact_replays:replay,missing:score([[0],[1]])};
}
function main(){
 const [mode,src,dst,deadline]=process.argv.slice(2);
 if(mode==='oracles'){fs.writeFileSync(dst,JSON.stringify(oracles(),null,2)+'\n',{flag:'wx'});return;}
 if(mode==='eye'){
  const gate=JSON.parse(fs.readFileSync(src));R.assert(gate.pass===true,'primary gate');
  const raw=JSON.parse(fs.readFileSync(ROOT+'/data/derived/messages.json')),S=R.NAMES.map(n=>raw.messages[n].values.slice(1));
  const values=score(S,['S2',...gate.companions]),kept={S2:values.S2};for(const s of gate.companions)kept[s]=values[s];
  // The raw bodies stay ignored for the mandatory independent replay.
  fs.writeFileSync(dst,JSON.stringify({S,kept,detail:values.rows,Eye_reads:1,names:R.NAMES})+'\n',{flag:'wx'});return;
 }
 R.assert(mode==='batch','mode');const jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');
 for(let i=0;i<jobs.length;i++){
  R.assert(Date.now()/1000<+deadline,'stage deadline');fs.writeSync(fd,JSON.stringify(packet(jobs[i]))+'\n');
  if((i+1)%32===0)process.stderr.write(JSON.stringify({done:i+1,total:jobs.length})+'\n');
 }fs.closeSync(fd);
 fs.writeFileSync(dst+'.IO.json',JSON.stringify({files:[...seen].map(x=>path.relative(ROOT,x)),packets:jobs.length},null,2)+'\n');
}
module.exports={score,source,substitutionSource,oracles};if(require.main===module)main();
