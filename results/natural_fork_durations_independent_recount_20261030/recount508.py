#!/usr/bin/env python3
import json, re, hashlib, sys, time, itertools, pathlib, math
from collections import defaultdict
P=pathlib.Path(__file__).resolve().parent
G=P/'generated'; G.mkdir(exist_ok=True)
ROOT=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle')
CAT=pathlib.Path('results/fingerprint_catalogue_20261029/PROTOCOL.json')
def dump(path,x): path.write_text(json.dumps(x,indent=2,ensure_ascii=False,sort_keys=True)+'\n')
def sha(b): return hashlib.sha256(b).hexdigest()
def clock(stage):
 with (G/'clock.jsonl').open('a') as f: f.write(json.dumps({'stage':stage,'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'monotonic':time.monotonic()})+'\n')
def normalize(raw,lang):
 s=raw.decode('utf-8'); a=re.search(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG[^\n]*\n',s,re.I)
 if a: s=s[a.end():]
 b=re.search(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG',s,re.I)
 if b: s=s[:b.start()]
 s=s.upper(); s=re.sub('[^A-Z'+('ÄÖÅ' if lang=='fi' else '')+']+', ' ',s).strip()
 return s,{'start':bool(a),'end':bool(b)}
def eligible(t): return range(10,len(t)-128)
def duration(t,a,b):
 for k in range(1,128):
  if t[a+k]==t[b+k]: return k
 return 128
def oracle(t):
 return [(a,b,duration(t,a,b)) for a in eligible(t) for b in range(a+1,len(t)-128) if t[a-10:a]==t[b-10:b] and t[a]!=t[b]]
def census(t, pairs=False):
 groups=defaultdict(list)
 for p in eligible(t): groups[t[p-10:p]].append(p)
 hist=[0]*128; count=0; contexts=0; overlap=0; out=[]
 for group in groups.values():
  if len(group)<2: continue
  fork=False
  for i,a in enumerate(group):
   for b in group[i+1:]:
    if t[a]==t[b]: continue
    fork=True; count+=1; overlap+=b-a<10
    k=duration(t,a,b); hist[k-1]+=1
    if pairs: out.append((a,b,k))
  contexts+=fork
 r={'count':count,'hist':hist,'fork_contexts':contexts,'overlap_lt10':overlap}
 return (r,sorted(out)) if pairs else r
def mixture(rows):
 rows=[r for r in rows if r['count']]
 if not rows: return None
 h=[sum(r['hist'][i]/r['count'] for r in rows)/len(rows) for i in range(128)]
 stop=sum(h[:127]); exposure=sum((i+1)*h[i] for i in range(127))+127*h[127]
 return {'hist':h,'mean_min':sum((i+1)*v for i,v in enumerate(h)),'p_le4':sum(h[:4]),'censored_q':1-stop/exposure,'trial_exposure':exposure,'stop_mass':stop,'pair_pooled_count':sum(r['count'] for r in rows)}
def compare(a,b):
 if a is None or b is None: return 'PARTIAL'
 return 'EXACT_RECOUNT' if a==b else 'DISAGREEMENT'
def synthetic():
 clock('artificial_start'); x='*** START OF THIS PROJECT GUTENBERG EBOOK TEST ***\r\nä ö å ß é a\tB\n*** END OF THE PROJECT GUTENBERG EBOOK TEST ***\nTAIL'
 assert normalize(x.encode(),'fi')[0]=='Ä Ö Å SS A B'
 assert normalize(x.encode(),'en')[0]=='SS A B'
 assert normalize(b'no marker!','en')==('NO MARKER',{'start':False,'end':False})
 texts=['A'*400,('ABCDEFGHIJX'+'B'*130+'ABCDEFGHIJY'+'C'*130)*2,('AB'*80+'C'+'AB'*80+'D')*2+'Z'*140]
 # Construct pair witnesses with unique 10-character preceding context and controlled continuation.
 for k in (1,4,8,127,128,129):
  ctx='ABCDEFGHIJ'; left='X'+'A'*127+'Q'; right='Y'+'B'*127+'R'
  if k<129: right=right[:k]+left[k]+right[k+1:]
  t=ctx+left+'Z'*20+ctx+right+'Z'*130
  assert duration(t,10,10+len(left)+20+10)==min(k,128)
  texts.append(t)
 # Endpoint equality excluded; strict last position len-129 included.
 assert list(eligible('X'*140))==[10,11]
 # serialize and reconstruct actual pipeline from raw bytes
 artificial=[]
 for i,t in enumerate(texts):
  raw=('header\n*** START OF THE PROJECT GUTENBERG EBOOK T ***\n'+t+'\n*** END OF THIS PROJECT GUTENBERG EBOOK T ***\nfooter').encode()
  (G/f'artificial_{i}.txt').write_bytes(raw); artificial.append({'path':str(G/f'artificial_{i}.txt'),'language':'en'})
 def rebuild():
  rr=[]
  for item in artificial:
   t,_=normalize(pathlib.Path(item['path']).read_bytes(),item['language']); r,ps=census(t,True)
   assert ps==oracle(t); assert sum(r['hist'])==r['count']; rr.append(r)
  return {'books':rr,'mixture':mixture(rr),'prose':f"pairs {sum(r['count'] for r in rr)}"}
 first=rebuild(); dump(G/'artificial_reference.json',first); assert rebuild()==json.loads((G/'artificial_reference.json').read_text())
 assert compare(first,first)=='EXACT_RECOUNT' and compare(first,None)=='PARTIAL'
 for kind in ('normalization','bin','tail','weight','report'):
  altered=json.loads(json.dumps(first))
  if kind=='normalization': altered['books'][0]['count']+=1
  elif kind=='bin': altered['books'][1]['hist'][0]+=1
  elif kind=='tail': altered['books'][1]['hist'][127]+=1
  elif kind=='weight': altered['mixture']['hist'][0]+=.1
  else: altered['prose']+=' changed'
  # Rehash mutation, then compare semantic payload, not hash identity.
  digest=sha(json.dumps(altered,sort_keys=True).encode()); assert len(digest)==64 and compare(first,altered)=='DISAGREEMENT'
 assert first['mixture'] is not None
 # Known discrete law tests censored exposure and distinguish a shifted bin and pooled weighting.
 h1=[0]*128; h1[0]=1; h1[127]=1
 h2=[0]*128; h2[3]=10
 known=[{'count':2,'hist':h1},{'count':10,'hist':h2}]
 m=mixture(known); assert abs(m['mean_min']-34.25)<1e-12
 assert abs(m['p_le4']-.75)<1e-12 and abs(m['censored_q']-(1-.75/34.0))<1e-12
 shifted=h1.copy(); shifted[0]-=1; shifted[1]+=1
 assert mixture([{'count':2,'hist':shifted},known[1]])!=m
 pooled=(sum((i+1)*h1[i] for i in range(128))+40)/12
 assert pooled!=m['mean_min']
 dump(P/'CONTROLS.json',{'oracle_whole_books':len(texts),'marker_unicode_boundary':True,'mutation_classes':['normalization','bin','tail','weight','report'],'comparison_branches':['EXACT_RECOUNT','DISAGREEMENT','PARTIAL'],'artificial_reconstruction':True,'reference_sha256':sha((G/'artificial_reference.json').read_bytes())})
 clock('artificial_complete')
def loadbooks():
 cat=json.loads(CAT.read_text()); return cat['source']['books']
def runbook(book, dest):
 raw=(ROOT/book['path']).read_bytes(); assert len(raw)==book['bytes'] and sha(raw)==book['sha256']
 t,markers=normalize(raw,book['language']); b=t.encode('utf-8'); (dest/f"{book['book']}.normalized.txt").write_bytes(b)
 r=census(t); r.update({'book':book['book'],'language':book['language'],'normalized_characters':len(t),'normalized_bytes':len(b),'normalized_sha256':sha(b),'markers':markers,'raw_sha256':sha(raw)})
 # independently check exact sets in deterministic excerpts
 checks=[]
 for start in (0,len(t)//2,max(0,len(t)-700)):
  excerpt=t[start:start+700]; a,ps=census(excerpt,True); assert ps==oracle(excerpt); checks.append({'start':start,'pairs':len(ps)})
 r['excerpt_checks']=checks
 assert (dest/f"{book['book']}.normalized.txt").read_bytes()==b
 return r
def pipeline(dest,books):
 dest.mkdir(parents=True,exist_ok=True); rows=[]
 for b in books:
  clock('begin_'+str(b['book'])); rows.append(runbook(b,dest)); clock('end_'+str(b['book'])); dump(dest/'checkpoint.json',rows)
 return {'books':rows,'mixtures':{l:mixture([r for r in rows if r['language']==l]) for l in ('en','fi')}}
if __name__=='__main__':
 mode=sys.argv[1]
 if mode=='controls': synthetic()
 elif mode=='pilot':
  books=loadbooks(); selected=[next(b for b in books if b['language']==l) for l in ('en','fi')]; start=time.monotonic(); out=pipeline(G/'pilot',selected); elapsed=time.monotonic()-start
  dump(P/'PILOT.json',{'selected':[b['book'] for b in selected],'elapsed_seconds':elapsed,'forecast_twice_nine_plus_reserve':elapsed*9+1200,'result':out}); assert elapsed*9+1200<10800
 elif mode=='full':
  result=pipeline(G/'full',loadbooks()); dump(P/'SEALED_RECOUNT.json',result); clock('scientific_seal')
 elif mode=='rebuild':
  result=pipeline(G/'empty_rebuild',loadbooks()); assert result==json.loads((P/'SEALED_RECOUNT.json').read_text()); dump(P/'REBUILD.json',{'empty_storage':True,'exact':True}); clock('rebuild_complete')
