"""Prospective natural-prose conditioning costs; likelihoods, never refutations."""
from sd1151_sourcesat import *
from fractions import Fraction
from scipy.stats import beta
import urllib.request,unicodedata

def qualify_books():
 res=read(R/'RESERVATIONS1151.json');doc=read(R/'PRICE_SOURCES1151.json');rows=[];rejected=doc.get('rejected_source_only',[])
 for r in doc['books']:
  raw=(ROOT/r['raw']['path']).read_text();body=raw[re.search(r'\*\*\* START OF .*?\*\*\*',raw,re.I).end():re.search(r'\*\*\* END OF .*?\*\*\*',raw,re.I).start()];lines=[s for s in body.splitlines() if s.strip()];fraction=sum(len(s)>55 for s in lines)/len(lines)
  if fraction<.45:rejected.append(r|dict(reason='SOURCE_ONLY_LOW_PROSE_LINE_FRACTION',fraction=fraction))
  else:rows.append(r|dict(longline_fraction=fraction))
 for bid in res['reserved_ids']:
  if len(rows)==4:break
  if bid in res['used_ids']:continue
  try:
   url=f'https://www.gutenberg.org/ebooks/{bid}.txt.utf-8';raw=urllib.request.urlopen(url,timeout=12).read();s=raw.decode('utf-8-sig');meta=s.split('*** START')[0];title=re.search(r'^Title:\s*(.+)$',meta,re.M);title=title.group(1).strip() if title else ''
   if not re.search(r'Language:\s*English',meta) or any(w in title.lower() for w in ('poem','verse','dictionary','catalog','index','cook','drama','faerie','queene')):continue
   start=re.search(r'\*\*\* START OF .*?\*\*\*',s,re.I);end=re.search(r'\*\*\* END OF .*?\*\*\*',s,re.I);body=s[start.end():end.start()];lines=[s for s in body.splitlines() if s.strip()];fraction=sum(len(s)>55 for s in lines)/max(1,len(lines));norm=re.sub('[^a-z]+',' ',unicodedata.normalize('NFKD',body.lower()).encode('ascii','ignore').decode()).strip()
   if fraction<.45 or len(norm)<30000:continue
   rp=G/f'books/PG{bid}.raw.txt';np=G/f'books/PG{bid}.txt';rp.write_bytes(raw);np.write_text(norm);rows.append(dict(book=bid,title=title,url=url,raw=pin(rp),normalized=pin(np),longline_fraction=fraction));res['used_ids'].append(bid)
  except Exception:continue
 assert len(rows)==4
 doc.update(books=rows,rejected_source_only=rejected);write(R/'PRICE_SOURCES1151.json',doc);res['used_ids']=sorted(set(res['used_ids']));write(R/'RESERVATIONS1151.json',res)
 return [r['book'] for r in rows]

@lru_cache(maxsize=16)
def prior_letters(name,text):return M97['tokenize'](name,text) if name.startswith('N_') else [ABC.index(c) for c in text]
def natural_prior(name,text,seed):
 vals=prior_letters(name,text);classes,neq=union_geometry();loc=collections.defaultdict(list)
 for b,row in enumerate(classes):
  for t,r in enumerate(row):loc[r].append((b,t))
 neigh=collections.defaultdict(set)
 for a,b in neq:neigh[a].add(b);neigh[b].add(a)
 rng=random.Random(seed);values={}
 for b,row in enumerate(classes):
  t=0
  while t<len(row):
   r=row[t]
   if r in values:t+=1;continue
   seq=[r]
   while t+len(seq)<len(row):
    k=len(seq);q=row[t+k]
    if q in values or q in seq or loc[q]!=[(bb,tt+k) for bb,tt in loc[r]]:break
    seq.append(q)
   for attempt in range(10000):
    pos=rng.randrange(len(vals)-len(seq)+1);local=dict(zip(seq,vals[pos:pos+len(seq)]));proposal=values|local
    if any(proposal[x]==proposal[y] for x in seq for y in neigh[x] if y in proposal):continue
    if name.startswith('N_'):
     ok=True;lex=M97['lexicon'](name)
     for cc in classes:
      pr=[]
      for q in cc:
       if q not in proposal:break
       pr.append(proposal[q])
      if M97['tokenize'](name,''.join(lex[a] for a in pr))!=pr:ok=False;break
     if not ok:continue
    values.update(local);break
   else:raise RuntimeError('Natural-prior source inequality/canonicality cap')
   t+=len(seq)
 return [[values[r] for r in row] for row in classes]

def iid_no_double(pt):
 total=Fraction(1);sizes=[4,4]+[3]*25;offsets=[sum(sizes[:j]) for j in range(27)]
 for b,row in enumerate(pt):
  prev={};den=1
  for t,a in enumerate(row):
   bank=[offsets[a]+r for r in range(sizes[a])];bank=bank if t<49 else [M97['chart'](b)[x] for x in bank];count=sum(prev.values()) if prev else 1;prev={g:count-prev.get(g,0) for g in bank};den*=sizes[a]
  total*=Fraction(sum(prev.values()),den)
 return total

def interval(k,n):
 lo=0. if k==0 else float(beta.ppf(.025,k,n-k+1));hi=1. if k==n else float(beta.ppf(.975,k+1,n-k));return [lo,hi]
def bits_interval(p):return [-math.log2(p[1]) if p[1] else None,-math.log2(p[0]) if p[0] else None]
def cheap(ct):
 c=collections.Counter(sum(ct,[]));N=sum(map(len,ct))
 return len(c)==83 and max(c.values())<=35 and 83*sum(v*v for v in c.values())<=N*(N+180) and not any(a==b for r in ct for a,b in zip(r,r[1:])) and all(next((t for t,(a,b) in enumerate(zip(ct[i],ct[j])) if a!=b),min(len(ct[i]),len(ct[j])))==f for i,j,f in TREE) and [a==b for a,b in zip(ct[0][:49],ct[1][:49])]==MASK

def main():
 clock('conditioning_price_before');training();ids=qualify_books();texts={b:(G/f'books/PG{b}.txt').read_text() for b in ids};rows=read(R/'CONDITIONING_PRICE1151.json')['rows'] if (R/'CONDITIONING_PRICE1151.json').exists() else [];n=128
 write(R/'PRICE_PROTOCOL1151.json',dict(frozen_before_draws=True,n_per_design=n,book_ids=ids,seeds='1151080000+10000*designindex+case',prior='Uniformly cycle four fresh prose books; each source uses seeded uniform verbatim offsets in maximal copy-union-consistent runs, conditioning only on source fork/mask inequalities and canonical tokenization. One independent uniform stated-key draw per packet. No ciphertext/no-double/flatness/source-score redraw. This is the original natural-window prior, not uniform over4gram-admission witnesses.',event='All fixed1149contract checks together. Separately report zero emitted adjacent doubles.',confidence='Two-sided95%Clopper-Pearson interval for sampled Bernoulli events; no independence across designs is claimed. NULL upper cost endpoint means infinity, not a finite estimate.',iid_reference_bits=-1018*math.log2(82/83),iid_reference_qualification='Exact for iid83glyph strings only; not asserted for correlated cipher outputs or repeated source classes.'))
 names=read(R/'SOURCESAT_SPEC1151.json')['scope_order']
 for index,name in enumerate(names):
  if any(r['id']==name for r in rows):continue
  full=nodouble=caps=0;weights=[];raw=[]
  for case in range(n):
   seed=1151080000+10000*index+case;bid=ids[case%len(ids)];key=draw(name,seed+500000000);pt=natural_prior(name,texts[bid],seed);ct=encode(name,key,pt);nd=not any(a==b for rr in ct for a,b in zip(rr,rr[1:]));nodouble+=nd
   try:ok=cheap(ct) and all(checks(measures(ct)).values());full+=ok
   except MetricCap:caps+=1
   if name=='H_IID':
    p=iid_no_double(pt);weights.append(float(p));raw.append(dict(seed=seed,book=bid,numerator=str(p.numerator),denominator=str(p.denominator)))
  row=dict(id=name,n=n,full_contract_successes=full,metric_caps=caps,full_probability_interval95=[interval(full,n)[0],interval(full+caps,n)[1]],conditioning_price_bits_interval95=bits_interval([interval(full,n)[0],interval(full+caps,n)[1]]),no_double_successes=nodouble,no_double_probability_interval95=interval(nodouble,n),no_double_price_bits_interval95=bits_interval(interval(nodouble,n)),qualification='Finite source/key-prior likelihood cost; never a cipher refutation. Infinite endpoints remain unresolved, not replaced by the iid17.8bit reference.')
  if weights:
   rng=random.Random(1151089999);means=sorted(sum(rng.choices(weights,k=n))/n for _ in range(1024));p=sum(weights)/n;ci=[means[25],means[998]];row['exact_conditional_iid_tape_no_double']=dict(mean_probability=p,price_bits=-math.log2(p),bootstrap_price_interval95=bits_interval(ci),scope='Each sampled source uses an exact integer dynamic program over independent uniform homophones, including the48/49chart boundary. Only the mean over natural sources is estimated; interval is a source-window bootstrap, not an exact population bound.');write(G/'price/H_IID_exact_source_probabilities.json',raw)
  rows.append(row);write(R/'CONDITIONING_PRICE1151.json',dict(status='IN_PROGRESS',rows=rows));print('PRICE',name,full,nodouble,row['conditioning_price_bits_interval95'],flush=True)
 write(R/'CONDITIONING_PRICE1151.json',dict(status='COMPLETE',rows=rows,exact_reference_bits=-1018*math.log2(82/83),rank_rule='Increasing full-contract cost lower endpoint; overlapping/unbounded intervals tie in frozen catalogue order. This is a prospective operational rank, not proof of relative model likelihood.'))
 clock('conditioning_price_complete')
if __name__=='__main__':main()
