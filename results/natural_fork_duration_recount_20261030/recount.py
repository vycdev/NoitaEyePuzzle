#!/usr/bin/env python3
import datetime, hashlib, json, random, re, subprocess, sys
from pathlib import Path
ROOT=Path('/Users/vycdev/code/NoitaEyePuzzle')
HERE=Path(__file__).resolve().parent
GEN=HERE/'generated'
ORIG=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/rising_hazard_theory_20261030/NATURAL_K.json')
L=[98,102,117,101,136,123,118,119,113]
def stamp(stage):
 with (HERE/'CLOCK.jsonl').open('a') as f: f.write(json.dumps({'stage':stage,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()})+'\n')
def canon(x): return json.dumps(json.loads(json.dumps(x,ensure_ascii=False)),sort_keys=True,ensure_ascii=False)
def save(path,obj): path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
def load_books():
 spec=json.loads((ROOT/'results/fingerprint_catalogue_20261029/PROTOCOL.json').read_text())['source']['books']; out=[]
 for b in spec:
  raw=(ROOT/b['path']).read_bytes(); assert len(raw)==b['bytes'] and hashlib.sha256(raw).hexdigest()==b['sha256']
  s=raw.decode('utf8'); m=re.search(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG[^\n]*\n',s,re.I)
  if m: s=s[m.end():]
  m=re.search(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG',s,re.I)
  if m:s=s[:m.start()]
  s=re.sub('[^A-Z]+' if b['language']=='en' else '[^A-ZÄÖÅ]+',' ',s.upper()).strip()
  alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ'+('ÄÖÅ' if b['language']=='fi' else '')+' '
  out.append((b,s,bytes(alphabet.index(c)+1 for c in s)))
 return out
def fast(s):
 p=GEN/'input.bin';p.write_bytes(s)
 return json.loads(subprocess.check_output([str(GEN/'counter'),str(p)]))
def brute(s):
 h=[0]*129; ctx=set(); n=overlap=0
 for a in range(10,len(s)-128):
  for b in range(a+1,len(s)-128):
   if s[a-10:a]!=s[b-10:b] or s[a]==s[b]:continue
   ctx.add(s[a-10:a]); n+=1; overlap+=b-a<10; k=1
   while k<128 and s[a+k]!=s[b+k]:k+=1
   h[k]+=1
 return dict(eligible_fork_pairs=n,contexts_with_fork=len(ctx),overlapping_phrase_pairs=overlap,histogram=h)
def stats(h):
 n=sum(h); cum=0; med=None
 for k,v in enumerate(h):
  cum+=v
  if cum>=n/2 and med is None:med=k
 return {'count':n,'mean_truncated_128':sum(k*v for k,v in enumerate(h))/n if n else None,'median_lower':med if n else None,'p_le4':sum(h[1:5])/n if n else None,'p_5_8':sum(h[5:9])/n if n else None,'histogram_1_to_63_and_64plus':h[1:64]+[sum(h[64:])]}
def controls(bs):
 # Two unique shared ten-byte contexts; unequal runs have first return at 3 and 7.
 prefix1=bytes(range(1,11));prefix2=bytes(range(11,21)); r=random.Random(562)
 pads=[bytes(r.randrange(40,256) for _ in range(150)) for _ in range(4)]
 sample=prefix1+b'abcZ'+pads[0]+prefix1+b'defZ'+pads[1]+prefix2+b'abcdefgZ'+pads[2]+prefix2+b'hijklmnZ'+pads[3]
 h=[0]*129;h[3]=1;h[7]=1
 expected={'eligible_fork_pairs':2,'contexts_with_fork':2,'overlapping_phrase_pairs':0,'histogram':h}
 empty=bytes(range(1,201));zero={'eligible_fork_pairs':0,'contexts_with_fork':0,'overlapping_phrase_pairs':0,'histogram':[0]*129}
 # Last fork deliberately lacks required trailing characters, so is excluded.
 cens=bytes(range(1,11))+b'A'+bytes(range(30,180))+bytes(range(1,11))+b'B'
 cases=[('hand_3_7',expected,fast(sample)),('unique_context',zero,fast(empty)),('end_excluded',zero,fast(cens)),('book_2000_bruteforce',brute(bs[0][2][:2000]),fast(bs[0][2][:2000]))]
 rows=[{'name':n,'expected':e,'actual':a,'pass':canon(e)==canon(a)} for n,e,a in cases];save(HERE/'CONTROLS.json',rows)
 if not all(r['pass'] for r in rows):sys.exit('FAILED_CONTROL')
def framed(bs):
 result={}
 for lang in ('en','fi'):
  pool=[x for x in bs if x[0]['language']==lang]
  for source in ('U1','U2'):
   pairs={f'{a+1}-{b+1}':{'forks':0,'observed_histogram':[0]*129,'censored_at':{},'prefix_length_histogram':{}} for a in range(9) for b in range(a+1,9)}
   for t in range(512):
    book,s,_=pool[t%len(pool)];r=random.Random(558100000+t*100+({'U1':1,'U2':2}[source])+(0 if lang=='en' else 10))
    if source=='U1': starts=[r.randrange(len(s)-n+1) for n in L]
    else:
     p=r.randrange(len(s)-sum(L)+1);starts=[]
     for n in L: starts.append(p);p+=n
    bodies=[s[p:p+n] for p,n in zip(starts,L)]
    for a in range(9):
     for b in range(a+1,9):
      x,y=bodies[a],bodies[b];m=min(len(x),len(y));p=0
      while p<m and x[p]==y[p]:p+=1
      if p==0 or p==m:continue
      d=pairs[f'{a+1}-{b+1}'];d['forks']+=1;d['prefix_length_histogram'][str(p)]=d['prefix_length_histogram'].get(str(p),0)+1
      k=1
      while p+k<m and x[p+k]!=y[p+k]:k+=1
      if p+k==m:d['censored_at'][str(k)]=d['censored_at'].get(str(k),0)+1
      else:d['observed_histogram'][k]+=1
   for d in pairs.values():
    n=d['forks']; h=d['observed_histogram'];d['p_1_4_lower']=sum(h[1:5])/n if n else None;d['p_5_8_lower']=sum(h[5:9])/n if n else None
   result[f'{lang}/{source}']=pairs
 return result
def main():
 GEN.mkdir(exist_ok=True);stamp('definitions and controls start');subprocess.run(['clang++','-O2','-std=c++17',str(HERE/'counter.cpp'),'-o',str(GEN/'counter')],check=True);bs=load_books();controls(bs);stamp('controls checkpoint')
 stamp('main start');ref=json.loads(ORIG.read_text());rows=[]
 for b,s,encoded in bs:
  z=fast(encoded); old=next(x for x in ref['books'] if x['book']==b['book']); fields=['eligible_fork_pairs','contexts_with_fork','overlapping_phrase_pairs','histogram'];comp={k:canon(z[k])==canon(old[k]) for k in fields};rows.append({'book':b['book'],'language':b['language'],'normalized_length':len(s),'census':z,'stats':stats(z['histogram']),'reference_field_equal':comp})
  save(HERE/'BOOK_CHECKPOINT.json',rows);stamp('book '+str(b['book']))
 langs={}
 for lang in ('en','fi'):
  rr=[x for x in rows if x['language']==lang];h=[sum(x['census']['histogram'][k] for x in rr) for k in range(129)]; probs=[sum(x['census']['histogram'][k]/x['census']['eligible_fork_pairs'] for x in rr)/len(rr) for k in range(129)];old=ref['languages'][lang]['equal_book_mixture'];langs[lang]={'pair_weighted':stats(h),'equal_book_mean':sum(k*p for k,p in enumerate(probs)),'equal_book_p_le4':sum(probs[1:5]),'equal_book_p_5_8':sum(probs[5:9]),'reference_equal_book_histogram_canonical_equal':canon(probs)==canon(old),'reference_max_absolute_difference':max(abs(a-b) for a,b in zip(probs,old))}
 out={'books':rows,'languages':langs,'pooled_count':sum(x['census']['eligible_fork_pairs'] for x in rows),'reference_pooled_count':sum(x['eligible_fork_pairs'] for x in ref['books']),'verdict':'NATURAL_K_AGREES' if all(all(x['reference_field_equal'].values()) for x in rows) else 'NATURAL_K_DISCREPANCY'};save(HERE/'CENSUS.json',out);stamp('main checkpoint')
 stamp('extension start');save(HERE/'FRAMED.json',framed(bs));stamp('extension checkpoint')
if __name__=='__main__':main()
