'use strict';
const fs=require('fs'),path=require('path'),readline=require('readline');
const [src,dst]=process.argv.slice(2);
const C=require(path.resolve(__dirname,'../coded_input_deck_20261030/coded705.cjs'));
const fd=fs.openSync(dst,'wx'),eq=C.same;
function runs(v){let out=[],n=0;for(const x of v){if(x)n++;else if(n){out.push(n);n=0;}}if(n)out.push(n);return out;}
function count(events,pt){
 const marked=pt.map(()=>new Set()),pairRuns=[],desired=[],observed=[],prefix=[],pairs=[];
 let hits=0,opp=0,full=0,ne=0;
 for(const e of events){desired.push(e.want.length);const flags=e.want.map((x,t)=>e.actual[t]===x);observed.push(flags.filter(Boolean).length);prefix.push(flags.indexOf(false)<0?flags.length:flags.indexOf(false));full+=flags.every(Boolean);ne++;}
 for(let i=0;i<events.length;i++)for(let j=0;j<i;j++){
  const a=events[i],b=events[j];if(a.donor!==b.donor)continue;
  const n=Math.min(a.want.length,b.want.length),v=[];
  for(let t=0;t<n;t++){
   if(a.want[t]!==b.want[t])throw Error('donor prefix mismatch');
   const ok=a.actual[t]===a.want[t]&&b.actual[t]===b.want[t];opp++;hits+=ok;v.push(ok);
   if(ok){marked[a.body].add(a.at+t);marked[b.body].add(b.at+t);}
  }
  pairRuns.push(...runs(v));pairs.push({i,j,n,hits:v.filter(Boolean).length,runs:runs(v)});
 }
 return {body_tick_coverage:marked.reduce((s,x)=>s+x.size,0),pair_ticks:hits,pair_opportunities:opp,pair_runs:pairRuns,desired_durations:desired,realized_event_ticks:observed,intact_prefix_durations:prefix,intact_events:full,events:ne,pairs};
}
async function main(){let b,last=-1,k0;for await(const line of readline.createInterface({input:fs.createReadStream(src),crlfDelay:Infinity})){
 const p=JSON.parse(line);if(p.control)continue;
 if(p.trial!==last){({base:b}=C.B.base(p.trial,p.stage));last=p.trial;}
 if(p.id==='K0'){
  if(!eq(p.pt,b.pt))throw Error('FACTORY_FAULT K0 source');
  k0=count(b.baseline_events.map(e=>({body:e.body,donor:e.source,at:e.at,want:e.tokens,actual:p.pt[e.body].slice(e.at,e.at+e.tokens.length)})),p.pt);continue;
 }
 if(p.id!=='P5')continue;
 const fresh=C.source('P5',p.trial,b);if(!eq(fresh.pt,p.pt)||!eq(fresh.frames,p.frames))throw Error('FACTORY_FAULT P5 source');
 const c=p.code,letters=C.B?require(path.resolve(__dirname,'../coded_input_deck_20261030/reused611/vendor/scripts/fingerprint_catalogue_20261029.cjs')).source(p.trial,0).pt.map(s=>s.slice()):null;
 for(const e of b.baseline_events){const at=Math.max(1,Math.round(e.at/c.mean)),len=Math.max(1,Math.round(e.tokens.length/c.mean));letters[e.body].splice(at,len,...e.tokens.slice(0,len));}
 for(const e of b.edits){const at=Math.max(0,Math.round(e.at/c.mean)),len=Math.max(1,Math.round(e.L/c.mean));for(const i of e.members)letters[i].splice(at,len,...e.tokens.slice(0,len));}
 let treeAlteredEvents=0,treeAlteredDesiredLetters=0,preGoodLetters=0,treeLostLetters=0;
 const es=b.baseline_events.map((e,j)=>{
  const a=p.source_receipt.events[j],actualLetters=p.frames[e.body].letters;
  const at=actualLetters.slice(0,a.letter_at).reduce((s,x)=>s+c.table[x].length,0),want=C.encode(c,e.tokens.slice(0,a.letter_duration));
  let altered=false;
  for(let t=0;t<a.letter_duration;t++){
   const ix=a.letter_at+t,pre=letters[e.body][ix],post=actualLetters[ix],expected=e.tokens[t];
   if(pre!==post&&post!==undefined){altered=true;treeAlteredDesiredLetters++;}
   if(pre===expected){preGoodLetters++;if(post!==expected&&post!==undefined)treeLostLetters++;}
  }
  treeAlteredEvents+=altered;
  return {body:e.body,donor:e.source,at,want,actual:p.pt[e.body].slice(at,at+want.length)};
 });
 const coded=count(es,p.pt);
 fs.writeSync(fd,JSON.stringify({trial:p.trial,language:p.language,K0:k0,P5:coded,treeAlteredEvents,treeAlteredDesiredLetters,preGoodLetters,treeLostLetters})+'\n');
 }
 fs.closeSync(fd);
}
main().catch(e=>{process.stderr.write(e.stack+'\n');process.exitCode=1;});
