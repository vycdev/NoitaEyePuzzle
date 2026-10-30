// Selection-matched isomorph detector. No key/plaintext fitting or decoding.
'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const ROOT=path.resolve(__dirname,'..'),OUT=path.join(ROOT,'results/isomorph_selection_matched_20261028');
const R=require('./related_text_models_20261025.cjs');
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const EXPECTED=[['A',6,67,7,70,34],['B',7,33,8,32,33],['C',7,67,8,65,33],['D',1,28,2,33,28],['E',6,67,8,68,30]];
function trimStarts(S){return S.map((s,i)=>Math.max(0,...S.slice(0,i).map(t=>R.lcp(s,t))));}
function detect(S){
 // The original report removes c0, then each message's longest prefix in an earlier
 // message. Enumerate ALL ordered distinct pairs, all offsets, and two-sided
 // maximal bijective windows. Reversal copies remain in the raw receipt.
 const cuts=trimStarts(S),hits=[];
 for(let i=0;i<S.length;i++)for(let j=0;j<S.length;j++)if(i!==j){
  const x=S[i],y=S[j];
  for(let off=1-x.length;off<y.length;off++){
   const lo=Math.max(cuts[i],cuts[j]-off,0,-off),hi=Math.min(x.length,y.length-off);if(hi-lo<24)continue;
   let e=lo,last=-1,distinct=0,ident=0,map=new Int16Array(83).fill(-1),rev=new Int16Array(83).fill(-1),cnt=new Int16Array(83);
   for(let s=lo;s<hi;s++){
    while(e<hi){const a=x[e],b=y[e+off];if((map[a]>=0&&map[a]!==b)||(rev[b]>=0&&rev[b]!==a))break;if(!cnt[a]){map[a]=b;rev[b]=a;distinct++;}cnt[a]++;ident+=a===b;e++;}
    const L=e-s,strength=L-distinct;
    if(e>last){if(L>=24&&4*ident<=L&&strength>=3){
     const arrows=Array.from(map, (v,k)=>[k,v]).filter(([k,v])=>v>=0);
     hits.push({i,j,start:s,end:e,other_start:s+off,other_end:e+off,offset:off,length:L,strength,distinct,literal_equalities:ident,arrows});
    }last=e;}
    const a=x[s],b=y[s+off];cnt[a]--;ident-=a===b;if(!cnt[a]){map[a]=-1;rev[b]=-1;distinct--;}
   }
  }
 }
 return {cuts,hits,canonical:hits.filter(h=>h.i<h.j)};
}
function replay(){
 const protocol=fs.readFileSync(path.join(OUT,'PROTOCOL.json')),freeze=JSON.parse(fs.readFileSync(path.join(OUT,'FREEZE.json')));
 if(sha(protocol)!==freeze.protocol_sha256||sha(fs.readFileSync(__filename))!==freeze.detector_sha256)throw Error('frozen protocol/source differs');
 const file=path.join(OUT,'DETECTOR_REPLAY.json');if(fs.existsSync(file))throw Error('replay already run');
 const before=new Date().toISOString(),raw=fs.readFileSync(path.join(ROOT,'data/derived/messages.json')),d=JSON.parse(raw).messages,S=R.NAMES.map(n=>d[n].values.slice(1));R.eq(S.map(s=>s.length),R.LENGTHS);
 const found=detect(S),expected=EXPECTED.map(([name,i,s,j,t,L])=>({name,expected:{i,j,start:s,end:s+L,other_start:t,other_end:t+L,offset:t-s,length:L},exact:found.canonical.some(h=>h.i===i&&h.j===j&&h.start===s&&h.other_start===t&&h.length===L),same_pair_offset:found.canonical.filter(h=>h.i===i&&h.j===j&&h.offset===t-s)}));
 const extras=found.canonical.filter(h=>!EXPECTED.some(([,i,s,j,t,L])=>h.i===i&&h.j===j&&h.start===s&&h.other_start===t&&h.length===L));
 const receipt={before_utc:before,after_utc:new Date().toISOString(),input_sha256:sha(raw),input_reads:1,protocol_sha256:sha(protocol),indexing:'zero-based c1 (original c index minus one); end exclusive',names:R.NAMES,cuts:found.cuts,expected,success:expected.every(x=>x.exact),ordered_passages:found.hits.length,canonical_passages:found.canonical.length,additional_passages:extras,all_ordered_passages:found.hits,rule:'STOP if any A-E missing; no retuning, Stage2/3/4 then not run',no_key_or_plaintext_fitted:true};
 fs.writeFileSync(file,JSON.stringify(receipt,null,2)+'\n',{flag:'wx'});console.log(JSON.stringify({success:receipt.success,expected:expected.map(x=>({name:x.name,exact:x.exact})),ordered_passages:found.hits.length,canonical_passages:found.canonical.length,additional:extras.length}));
}
module.exports={detect,trimStarts,EXPECTED,ROOT,OUT};if(require.main===module){if(process.argv[2]!=='replay')throw Error('command');replay();}
