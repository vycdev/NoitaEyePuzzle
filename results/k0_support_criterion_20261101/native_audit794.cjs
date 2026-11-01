'use strict';
process.stderr.write('794_INDEPENDENT_NATIVE_AUDIT_ENTRY\n');
const fs=require('fs'),crypto=require('crypto'),readline=require('readline'),path=require('path');
const ROOT='/Users/vycdev/code/NoitaEyePuzzle',H=ROOT+'/results/arc_parity_20261101';
const E=require(ROOT+'/results/eye_map_source_20261030/generated/closure/vendor/results/lf4_k0_fresh_replication_20261030/encoders.cjs');
const assert=(p,s)=>{if(!p)throw Error(s);},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),ids=n=>Array.from({length:n},(_,i)=>i);
function physical(S,tape){
 let cards=ids(S.length),next=[];
 for(let site=0;site<S.length;site++)next.push(cards[S[site]]);
 cards=next;
 for(const pair of tape){const a=cards[pair[0]];cards[pair[0]]=cards[pair[1]];cards[pair[1]]=a;}
 return cards;
}
function orderCycles(S,start){
 const out=[],seen=new Set(),cycles=[];
 for(const root of [start,...ids(S.length)]){
  if(seen.has(root))continue;
  let c=[],p=root;
  while(!seen.has(p)){seen.add(p);out.push(p);c.push(p);p=S[p];}
  assert(p===root,'bad cycle');cycles.push(c);
 }
 return {out,cycles};
}
async function main(){
 const [input,output]=process.argv.slice(2),lines=readline.createInterface({input:fs.createReadStream(input),crlfDelay:Infinity});
 let frames=0,tapes=0,certificates=0,letters=0;
 const languages={},classes={},minima={},seen=new Set();
 for await(const line of lines){
  const z=JSON.parse(line),p=path.resolve(ROOT,z.saved_key_input.path);
  assert(p.startsWith(H+'/generated/main/'),'outside exact saved main-key namespace');
  assert(/\/part[01]\/keys\d+\/keys\.jsonl$/.test(p),'unexpected key file');
  const bytes=fs.readFileSync(p);
  assert(crypto.createHash('sha256').update(bytes).digest('hex')===z.saved_key_input.sha256,'saved key changed');
  const q=JSON.parse(bytes),k=q.keys.K0;
  assert(q.trial===z.trial && q.index===z.index && k.trial===z.trial,'trial join');
  assert(Object.keys(q.sources).length===0,'main key contains unexpected source object');
  assert(!seen.has(z.trial),'duplicate frame');seen.add(z.trial);
  const R=new Set(k.read),F=new Set(k.regionF),P=k.read.filter(p=>R.has(k.S[p])).sort((a,b)=>a-b),geom=orderCycles(k.S,k.read[0]);
  assert(eq(P,z.mandatory_read_preimages),'mandatory set');
  assert(eq(geom.cycles.map(c=>c.length).sort((a,b)=>a-b),z.S_cycle_types),'cycle type');
  const fo=geom.out.filter(p=>F.has(p)),no=geom.out.filter(p=>!F.has(p));
  for(const c of z.prescribed){
   const [nf,nn]=c.sizes,WF=fo.slice(0,nf),WN=no.slice(0,nn),W=new Set(WF.concat(WN)),blocked=P.filter(p=>!W.has(p));
   assert(eq(blocked,c.blocked.map(v=>v.p)),'obstruction list');
   assert((blocked.length>0)===(c.classification==='STRUCTURALLY_IMPOSSIBLE'),'class');
   assert(c.feasible_language===(blocked.length===0),'language feasibility');
   assert(c.seeded_cap_feasible===(blocked.length?false:null),'seeded unresolved');
   for(const v of c.blocked){
    assert(R.has(v.p) && !W.has(v.p) && k.S[v.p]===v.target && k.read[v.letter]===v.target,'universal fixed-preimage certificate');
    const witness=Array.from({length:8},()=>[WF[0],WF[1]]),U=physical(k.S,witness);
    assert(U[v.p]===v.target,'physical fixed preimage');certificates++;
   }
   const name=c.sizes.join('/')+'_'+c.classification;classes[name]=(classes[name]||0)+1;
  }
  for(const m of z.minima){
   const WF=m.WF,WN=m.WN,W=new Set(WF.concat(WN));
   assert(WF.length>=2 && WN.length===2 && P.every(p=>WF.includes(p)),'minimum required support');
   const required=m.kind==='arbitrary'?Math.max(2,P.length):Math.max(2,...P.map(p=>fo.indexOf(p)+1));
   assert(WF.length===required && eq(m.sizes,[required,2]),'exact language minimum');
   assert(WF.every(p=>F.has(p)) && WN.every(p=>!F.has(p)),'support regions');
   if(m.kind==='orbit_prefix')assert(eq(WF,fo.slice(0,required)),'prefix minimum');
   assert(m.seeded_cap_feasible_upper===null,'unproved seeded upper bound');
   assert(m.tapes.length===k.read.length,'tape count');
   for(let a=0;a<k.read.length;a++){
    const tape=m.tapes[a];
    assert(tape.length===8 && tape.every(([x,y])=>x!==y&&W.has(x)&&W.has(y)),'eight legal non-self steps');
    const U=physical(k.S,tape),T=E.pull(83,tape),actual=T.map(p=>k.S[p]);
    assert(eq(U,actual),'independent physical / vendored tape replay');
    assert(!R.has(U.indexOf(k.read[a])),'accepted inverse predicate');
    assert(k.read.every(p=>U[p]!==k.read[a]),'actual accepted-action predicate');
    tapes++;
   }
   minima[m.kind]=(minima[m.kind]||0)+1;
  }
  const prefix=z.minima.find(m=>m.kind==='orbit_prefix'),w=prefix.WF.length+2;
  const delta=8*k.read.length*Math.log2(w*(w-1)/(83*82));
  assert(Math.abs(delta-z.prefix_proposal_word_description_delta_bits)<1e-9,'nominal description arithmetic');
  frames++;letters+=k.read.length;languages[z.language]=(languages[z.language]||0)+1;
  if(frames%512===0)process.stderr.write('794_NATIVE_AUDIT_PROGRESS '+frames+'\n');
 }
 assert(frames===4096,'complete frame count');
 fs.writeFileSync(output,JSON.stringify({status:'PASS',frames,letters,tapes,certificates,languages,classes,minima,
  independent_json_parser:true,independent_physical_cards:true,vendored_tape_replay:true,
  literal_seeded_minimum_claimed:false,packet_or_ciphertext_files_opened:0,errors:0},null,2)+'\n');
}
main().catch(e=>{process.stderr.write(e.stack+'\n');process.exitCode=1;});
