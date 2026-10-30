// Truth-labelled isomorph offsets on fresh related-text controls, no key fitting.
'use strict';
const R=require('./related_text_models_20261025.cjs'),W=require('./related_text_models_words_20261025.cjs'),fs=require('fs'),path=require('path');
function scan(S){
 let hits=[];
 for(let i=0;i<9;i++)for(let j=i+1;j<9;j++){
  let x=S[i],y=S[j];
  for(let off=1-x.length;off<y.length;off++){
   let lo=Math.max(0,-off,25,25-off),hi=Math.min(x.length,y.length-off);if(hi-lo<24)continue;
   let e=lo,last=-1,distinct=0,ident=0,map=new Int16Array(83).fill(-1),rev=new Int16Array(83).fill(-1),cnt=new Int16Array(83);
   for(let s=lo;s<hi;s++){
    while(e<hi){let a=x[e],b=y[e+off];if((map[a]>=0&&map[a]!==b)||(rev[b]>=0&&rev[b]!==a))break;if(!cnt[a]){map[a]=b;rev[b]=a;distinct++;}cnt[a]++;ident+=a===b;e++;}
    let L=e-s,strength=L-distinct;if(e>last){if(L>=24&&4*ident<=L&&strength>=3)hits.push({i,j,start:s,end:e,other_start:s+off,offset:off,length:L,strength});last=e;}
    let a=x[s],b=y[s+off];cnt[a]--;ident-=a===b;if(!cnt[a]){map[a]=-1;rev[b]=-1;distinct--;}
   }
  }
 }return hits;
}
function stats(S,hits){
 let out=[];for(let th of [3,5,7]){let hs=hits.filter(h=>h.strength>=th),tr=hs.filter(h=>(h.i<3&&h.j<3)||(h.i>=6&&h.j>=6));out.push(hs.length,hs.filter(h=>h.offset===0).length,hs.filter(h=>h.offset!==0).length,tr.length,tr.filter(h=>h.offset===0).length,tr.filter(h=>h.offset!==0).length);}
 return out;
}
function declare(){
 R.guard('predeclare fresh isomorph-core and offset truth checks');R.put('ISOMORPH_PROTOCOL.json',{created_utc:new Date().toISOString(),source_cases:['Original selected char/.04 triples for shared2/3/5','Selected equal-word-root sources for shared2/3/5'],sets_per_case:512,detector:'Same maximal bijective windows as original battery: both c1 indices>=25,length>=24, numerical identity<=25%, strength=length-distinct; thresholds3/5/7. New checks retain offsets rather than only graph incidence/counts.',truth:'For each detected hit, full-span plaintext equality; repeated-cipher-label sites in the left span form its core. Core-exact requires plaintext agreement at all those corresponding sites. Also report fraction of core sites agreeing. These are supplied-key corpus priors, not posterior guarantees for Eyes.',network:'Retain global/within-triple zero/nonzero shift counts by strength. Recheck five previously published maps and the timed A/C/E composition; that composition is redundant, not independent evidence. A detected isomorph alone does not establish copied plaintext or a precise edit boundary.',seeds:'Source SEED+4600000000+case*100003+trial*131; key SEED+4700000000+case*100003+trial*137.',no_unknown_key_fit:true,original_key_gate_credit_or_change:0});
}
function generate(){
 R.guard('fresh related-text isomorph offset and core controls');let cases=[];for(let f of ['shared_2','shared_3','shared_5'])cases.push({family:f,source:'char',cell:2});for(let s of R.get('WORD_ROOT_SELECTION.json').selected)cases.push({family:s.family,source:'equal_word_root',cell:s.cell});let rows=[],summaries=[];
 for(let [caseid,config] of cases.entries()){
  let featureRows=[],checks=[];
  for(let t=0;t<512;t++){
   if(t%64===0)R.guard();let lang=t%2?'fi':'en',c=R.corpora()[lang],rng=R.A.rng(R.SEED+4600000000+caseid*100003+t*131),p=config.source==='char'?R.source(c,R.cells()[config.cell],rng):W.source(c,W.CELLS[config.cell],rng),k=R.key(config.family,c.alphabet.length,R.A.rng(R.SEED+4700000000+caseid*100003+t*137),c),ct=p.plaintext.map(x=>R.encode(k,x)),hits=scan(ct);
   for(let h of hits){let counts={};for(let a= h.start;a<h.end;a++)counts[ct[h.i][a]]=(counts[ct[h.i][a]]||0)+1;let core=R.ids(h.length).filter(q=>counts[ct[h.i][h.start+q]]>1),same=R.ids(h.length).map(q=>p.plaintext[h.i][h.start+q]===p.plaintext[h.j][h.other_start+q]);rows.push({case:caseid,trial:t,language:lang,...config,...h,full_exact:same.every(Boolean),core_exact:core.every(q=>same[q]),core_sites:core.length,core_agreements:core.filter(q=>same[q]).length});}
   featureRows.push(stats(ct,hits));if(t<2)checks.push({case:caseid,trial:t,source:p,key:k,ciphertext:ct,hits,features:stats(ct,hits)});
  }
  R.put('generated/ISOMORPH_CASE_'+caseid+'.json',{config,features:featureRows});R.put('generated/ISOMORPH_CASE_'+caseid+'_CHECKS.json',checks);summaries.push({case:caseid,...config,sets:512});console.log(JSON.stringify(summaries.at(-1)));
 }
 R.put('generated/ISOMORPH_TRUTH_ROWS.json',rows);R.put('ISOMORPH_CASES.json',{status:'COMPLETE',cases:summaries,hits:rows.length,created_utc:new Date().toISOString()});
}
function target(){
 R.guard('published isomorph offsets, after fresh supplied-key core validation');let raw=fs.readFileSync(path.join(R.ROOT,'data/derived/messages.json'));R.eq(R.sha(raw),'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08');let d=JSON.parse(raw).messages,S=R.NAMES.map(n=>d[n].values.slice(1)),hits=scan(S);
 R.put('ISOMORPH_EYE.json',{created_utc:new Date().toISOString(),features:stats(S,hits),hits,note:'All-nine exposed data, known isomorphs; no new holdout or plaintext authentication.'});console.log(JSON.stringify({hits:hits.length,strength7:hits.filter(h=>h.strength>=7).length}));
}
module.exports={scan,stats};if(require.main===module){let [stage]=process.argv.slice(2);({declare,generate,target}[stage]||(()=>{throw Error('stage')}))();}
