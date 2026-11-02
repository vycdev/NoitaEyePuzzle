"""Independent feature recount; no production scorer/generator imports."""
from common917 import *
def run():
 checkpoint('independent_recheck_before');started=time.monotonic();freeze=read(R/'READABILITY_FREEZE.json');assert sha(R/'READABILITY_V3.md')==freeze['rule_sha256'];base=read(D904/'CALIBRATION.json')['rules'];cache={};counts=collections.Counter();diff=0.;n=0
 for A in [27,30]:
  words=[(O/f'text{b}.txt').read_text().split() for b in SETS[A]['T']];un=collections.Counter(w for ws in words for w in ws);bi=collections.Counter((a,b) for ws in words for a,b in zip(ws,ws[1:]));cache[A]=(un,bi,sum(un.values()),len(un),np.load(O/f'lm{A}.npy'))
 for filename in ['calibration.jsonl','heldout.jsonl']:
  with (G/filename).open() as inp:
   for line in inp:
    row=json.loads(line);pt=row['plaintext'];A=row['A'];abc=alphabet(A);un,bi,N,V,lp=cache[A];b=base[str(A)];rr=freeze['rules'][str(A)];uc=[];oov=0;grams=[];ratios={a:[] for a in [1.,10.,100.]};npair=0;asc=0;nt=0;nrepeat=0
    assert [len(x) for x in pt]==L and all(pt[i][:f]==pt[j][:f] and pt[i][f]!=pt[j][f] for i,j,f in TREE)
    for body in pt:
     for j in range(3,len(body)):
      index=0
      for v in body[j-3:j+1]:index=index*A+v
      grams.append(float(lp[index]))
     ws=''.join(abc[v] for v in body).split(' ')[1:-1];ws=[w for w in ws if w];trigrams=[tuple(ws[j:j+3]) for j in range(len(ws)-2)];nt+=len(trigrams);nrepeat+=len(trigrams)-len(set(trigrams))
     for w in ws:
      uc.append(-math.log((un[w]+.1)/(N+.1*(V+1))));oov+=len(w) if w not in un else 0
     for u,v in zip(ws,ws[1:]):
      npair+=1;asc+=u<=v;p=(un[v]+.1)/(N+.1*(V+1))
      for a in ratios:ratios[a].append(math.log((bi[u,v]+a*p)/(un[u]+a)/p))
    f=dict(score=math.fsum(grams),unigram_cost=math.fsum(uc),oov_chars=oov,repeat_trigram_fraction=nrepeat/max(1,nt),ascending_pair_fraction=asc/max(1,npair),llr={str(a):math.fsum(vals)/max(1,npair) for a,vals in ratios.items()})
    for key in ['score','unigram_cost','oov_chars','repeat_trigram_fraction','ascending_pair_fraction']:
     e=abs(f[key]-row['features'][key]);diff=max(diff,e);assert e<1e-7,(filename,key,e)
    for a in ratios:
     e=abs(f['llr'][str(a)]-row['features']['llr'][str(a)]);diff=max(diff,e);assert e<1e-7
    accepted=f['score']>=b['ngram_floor']-1e-7 and f['unigram_cost']+2*oov<=b['word_ceiling']+1e-7 and f['llr'][str(rr['alpha'])]>=rr['llr_floor']-1e-7 and f['repeat_trigram_fraction']<=rr['repeat_ceiling']+1e-7 and f['ascending_pair_fraction']<=rr['ascending_ceiling']+1e-7
    if filename=='heldout.jsonl':assert accepted==row['accepted'];counts[A,row['kind'],'accepted']+=int(accepted)
    n+=1
 h=read(R/'HELDOUT.json')
 for A in [27,30]:
  for k,c in h['summaries'][str(A)]['accepted'].items():assert counts[A,k,'accepted']==c
 for pin in read(R/'PINS.json')['files']:assert sha(R/pin['copy'])==pin['sha256']
 write(R/'RECHECK.json',dict(pass_recheck=True,rows=n,max_feature_difference=diff,comparison_tolerance=1e-7,heldout_counts_match=True,pinned_copies_unchanged=True,seconds=time.monotonic()-started));charge('independent_recheck',time.monotonic()-started);checkpoint('independent_recheck_complete',rows=n)
if __name__=='__main__':run()
