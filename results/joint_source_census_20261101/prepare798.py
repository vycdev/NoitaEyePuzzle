print('798_PREPARE_ENTRY',flush=True)
from base798 import *
def between(text,start,end):
 assert text.count(start)==1,(start,text.count(start));i=text.index(start);j=text.index(end,i);return text[i:j]
def run():
 clock('stage0_extract_before');extra=[]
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
 # Identical source-function extraction, including the two previously repaired
 # import locators. Only the task-owned runner is new; no retry/source selection.
 text=text.replace('793_SOURCE_ONLY_NODE_ENTRY','798_SOURCE_ONLY_NODE_ENTRY')
 text+='\n'+(D/'runner798.cjs').read_text()
 (G/'source_core798.cjs').write_text(text)
 old=read(OLD/'INPUT_ALLOWLIST.json');books=old['books']
 paths=[OLD/n for n in ['INPUT_ALLOWLIST.json','GENERATED_MANIFEST.json','REPRODUCE.md','SOURCE_REPLAY_FREEZE.json','observer793.py','pilot793.py']]
 paths+=[HIST/n for n in ['MAIN_COUNTS_PART0.json','MAIN_COUNTS_PART1.json','GENERATED_MANIFEST.json','REPRODUCE.md','source781.cjs']]
 paths += [ROOT/'results/joint_source_filter_20261101'/n for n in ['INPUT_ALLOWLIST.json','EXTRACTION.json','GENERATED_MANIFEST.json','REPRODUCE.md','CONTROL_VALIDATION.json','DECISION.json','generated/pilot_jobs.json','generated/pilot_proposals.json','generated/pilot_sources.jsonl']]
 paths += extra + [ROOT/'results/key_selected_return_20261031/boot754.py']
 # Only the six exact source/census streams named by the inherited allowlist.
 paths += [BULK/n for n in ['sources0.jsonl','sources1.jsonl','main/part0/sources.jsonl','main/part1/sources.jsonl']]
 paths += [OLD/'generated/source_core793.cjs',OLD/'generated/rejected_sources.jsonl',OLD/'generated/independent_census.jsonl']
 paths += [pathlib.Path(b['resolved']) for b in books]
 expected={p['path']:p for p in old['files']}
 expected.update({p['path']:p for p in read(OLD/'SOURCE_REPLAY_FREEZE.json')['extra_input_pins']})
 for p in read(OLD/'GENERATED_MANIFEST.json')['files']:expected[str(OLD/p['path'])]=p
 pins=[]
 for p in dict.fromkeys(paths):
  pin=dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p));want=expected.get(str(p))
  if want:assert pin['sha256']==want['sha256'] and pin['bytes']==want['bytes'],str(p)
  pins.append(pin)
 save('INPUT_ALLOWLIST.json',dict(files=pins,books=books,source_only=True,excluded=['all scratch','raw Eye files, keys, answers, ciphertext packets','running794/795 outputs','other clone writes'],resolution='Exact inherited allowlist, source-replay freeze and generated manifests only. No recursive input discovery.'))
 save('EXTRACTION.json',dict(files={str(p):sha(p) for p in extra},source_core_sha256=sha(G/'source_core798.cjs'),historical_namespace=781000000,source_functions_only=True,clock=clock('stage0_extract_after')))
if __name__=='__main__':run()
