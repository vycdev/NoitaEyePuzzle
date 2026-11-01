print('793_PREPARE_REPLAY_ENTRY',flush=True); import faulthandler; faulthandler.enable()
from base793 import *

def between(text,start,end):
 assert text.count(start)==1,(start,text.count(start));i=text.index(start);j=text.index(end,i);return text[i:j]

def run():
 clock('stage2_rejection_prepare_before');assert read(D/'CENSUS.json')['status']=='REPLICATED'
 jobs=read(G/'CENSUS_REJECTION_JOBS.json')['jobs'];extra=[]
 book_order=[b['book'] for b in read(D/'INPUT_ALLOWLIST.json')['books']]
 main=[]
 for slot in range(2):
  p=HIST/f'MAIN_COUNTS_PART{slot}.json';c=read(p);extra.append(p)
  for drop in c['dropped']:
   for law in SELECTED:
    if law in drop['cells']:jobs.append(dict(stage='main',law=law,slot=slot,ordinal=drop['index']//2,drop_index=drop['attempt'],trial=drop['trial'],book=book_order[drop['trial']%9],language='en' if drop['trial']%9<3 else 'fi',expected_hash=None,expected_violations=None))
  main.append({k:c[k] for k in ['accepted_trials','source_attempts','whole_trial_source_drops','source_failures_by_cell']})
 save('MAIN_SOURCE_COUNTS.json',dict(parts=main,scope='Whole-trial joint source filter; selected-law failures are marginal among the same proposals, not independent proposals. No cipher measurements read.'))
 jobs.sort(key=lambda q:(q['stage'],q['slot'],q['ordinal'],q['drop_index'],q['law']))
 assert len({(q['stage'],q['law'],q['trial']) for q in jobs})==len(jobs)
 save('REJECTION_JOBS.json',dict(count=len(jobs),counts=dict(collections.Counter(q['stage']+'/'+q['law'] for q in jobs)),jobs=jobs),G)
 names={'r':'scripts/related_text_models_20261025.cjs','a':'scripts/anomaly_scan_20261025.cjs','m':'scripts/idea_marathon_5_20261028.cjs','p':'scripts/fingerprint_catalogue_20261029.cjs','w':'scripts/mixing_dial_confirmation_20261029.cjs','edit':'results/marathon31_delayed_commit_20261030/source.cjs'}
 src={k:(VENDOR/n).read_text() for k,n in names.items()};extra += [VENDOR/n for n in names.values()]
 source=(HIST/'source781.cjs').read_text()
 primitives=between(src['r'],'function shuffle(','function poisson(')
 oldrng=between(src['a'],'function rng(seed)','function shuffle(')
 normalize=between(src['m'],'function normalize(','\nfunction ')
 psource=between(src['p'],'function source(trial,dose)','function cycle(')
 total=between(src['w'],'function totalEye(','function cipher(')
 forks=between(src['edit'],'function forks()','function editedSource(')
 edited=between(src['edit'],'function editedSource(','function packet(')
 rand=between(src['edit'],'function rand(','function forks()')
 suffix=between(source,'function rng(...tag)','module.exports=')
 duplicate="const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex'),cache=new Map();"
 assert suffix.count(duplicate)==1;suffix=suffix.replace(duplicate,'')
 # Observational-only passage provenance: retain the original RNG call,
 # returned words, and output letters. Hash checks below certify this change.
 old='function passage(n){let at=r.below(W.length-n);return W.slice(at,at+n).map(w=>w.text);}'
 new='function passage(n){let at=r.below(W.length-n);passageTrace.push({word_index:at,at:W[at].at,end:W[at+n-1].at+W[at+n-1].text.length,n});return W.slice(at,at+n).map(w=>w.text);}'
 assert suffix.count(old)==1;suffix=suffix.replace(old,new)
 old='const word=()=>W[r.below(W.length)].text;';assert suffix.count(old)==1;suffix=suffix.replace(old,'const passageTrace=[];'+old)
 old='plan,baseline_attempts:b.structural_attempts||1,source_hash:sha(pt)};';assert suffix.count(old)==1;suffix=suffix.replace(old,'plan,passageTrace,baseline_attempts:b.structural_attempts||1,source_hash:sha(pt)};')
 header="""console.log('793_SOURCE_ONLY_NODE_ENTRY');
'use strict';
const fs=require('fs'),crypto=require('crypto');
const cfg=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));
const allowed=new Set(cfg.books.map(b=>b.resolved));
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
const R=(()=>{const ids=n=>Array.from({length:n},(_,i)=>i);function assert(x,m='assert'){if(!x)throw Error(m);}function eq(a,b){assert(JSON.stringify(a)===JSON.stringify(b),'not equal');}
"""
 text=header+primitives+oldrng+'\nreturn {ids,assert,eq,lcp,shuffle,sample,A:{rng},LENGTHS:'+canon(L)+',PREFIX:'+canon(PREFIX)+'};})();\n'
 text+='const OPEN='+canon(OPEN)+',L='+canon(L)+';\n'+normalize+'\n'
 text+="const Books={load(){if(this.cache)return this.cache;return this.cache=cfg.books.map(b=>{if(!allowed.has(b.resolved))throw Error('read allowlist');const raw=fs.readFileSync(b.resolved);if(crypto.createHash('sha256').update(raw).digest('hex')!==b.sha256)throw Error('book hash');return {...b,text:normalize(raw.toString('utf8'),b.language),alphabet:b.language==='en'?'ABCDEFGHIJKLMNOPQRSTUVWXYZ ':'ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÅ '};});}};\n"
 text+='const P=(()=>{const SEED=202610292314;function loadBooks(){return Books.load();}\n'+psource+'return {source};})();\n'
 text+='const W=(()=>{const B=Books;\n'+total+'return {totalEye};})();\n'
 text+="const Q={source(trial,arm){if(arm!=='A')throw Error('source-only arm');return W.totalEye(trial,.6);}};\n"
 text+='const Old=(()=>{const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),tree=S=>S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t)));\n'+rand+forks+edited+"return {R,base:trial=>editedSource({id:'TB3',trial,source_trial:trial,m:16,level:3,c:.015673386})};})();\n"
 text+="const cache=new Map();\n"+suffix
 text+="\nconst fd=fs.openSync(process.argv[3],'wx');let n=0;for(const job of cfg.jobs){if(!['CIRCULATION_URN','RECORD_LEMMA_FIELDS'].includes(job.law))throw Error('law allowlist');const q=make(job.law,job.trial);if(q.book!==job.book||q.language!==job.language)throw Error('book join');if(job.expected_hash!==null&&q.source_hash!==job.expected_hash)throw Error('historical hash mismatch');const bad=bad24(q.pt);if(!bad.length)throw Error('recorded reject is legal');if(job.expected_violations!==null&&JSON.stringify(bad)!==JSON.stringify(job.expected_violations))throw Error('historical reject mismatch');fs.writeSync(fd,JSON.stringify({job,source:q,original_violations:bad})+'\\n');if(++n%256===0)console.log('793_REJECT_REPLAY',n);}fs.closeSync(fd);console.log('793_REJECT_REPLAY_DONE',n);\n"
 (G/'source_core793.cjs').write_text(text)
 save('SOURCE_REPLAY_FREEZE.json',dict(clock=clock('source_replay_frozen'),jobs_sha256=sha(G/'REJECTION_JOBS.json'),extra_input_pins=[dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)) for p in extra],code_sha256=sha(G/'source_core793.cjs'),source_function_graph=['historical anomaly rng + related shuffle/sample/lcp','fingerprint.source(trial,0) -> totalEye(trial,.6) -> editedSource(TB3)','source781.make(selected law, recorded rejected trial) -> word/passage streams -> clipped final text','only source functions extracted, no require of historical modules, key/codec/detector/supervisor never loaded'],instrumentation='passageTrace records normalized donor coordinates without changing RNG calls or text; every census rejected source must match its historical full source hash and forbidden runs',main_rejects='Exact main rejected seeds and bad-law IDs were saved, but source hashes were not. Same source generator; independent suffix reconstruction and all stored main accepted source hashes are validation witnesses.'))
 save('source_jobs.json',dict(books=read(D/'INPUT_ALLOWLIST.json')['books'],jobs=jobs),G)
 save('STAGE2_REJECTION_PREPARE_CHECKPOINT.json',dict(clock=clock('stage2_rejection_prepare_after'),jobs=len(jobs)))

if __name__=='__main__':run()
