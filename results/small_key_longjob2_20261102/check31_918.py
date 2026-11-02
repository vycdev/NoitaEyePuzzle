"""Independent selected-rule recount, without production feature/acceptance calls."""
from common918 import *
from finnish918 import NUMLEX
checkpoint('stage4_independent_audit_before');start=time.monotonic();freeze=read(R/'READABILITY_V31_A30_FREEZE.json');r=freeze['rule'];base=read(D917/'generated/pins/904/CALIBRATION.json')['rules']['30'];un=collections.Counter();bi=collections.Counter();texts=[]
for bid in SETS[30]['T']:
 ws=(D917/f'generated/pins/books/text{bid}.txt').read_text().split();texts.append(ws);un.update(ws);bi.update(zip(ws,ws[1:]))
N=sum(un.values());V=len(un);mode=r['tag_mode'];width=int(mode[1])
def symbol(w):return 'W:'+w if mode[0]=='H' and un[w]>=20 else 'S:'+w[-width:]
mu=collections.Counter();mb=collections.Counter()
for ws in texts:
 zz=[symbol(w) for w in ws];mu.update(zz);mb.update(zip(zz,zz[1:]))
MN=sum(mu.values());MV=len(mu);lp=np.load(D917/'generated/pins/books/lm30.npy');counts=collections.Counter();maxerr=0.;rows=0
for filename in ['calibration31.jsonl','heldout31.jsonl']:
 with (G/filename).open() as inp:
  for line in inp:
   packet=json.loads(line);pt=packet['plaintext'];assert [len(x) for x in pt]==L and all(pt[i][:f]==pt[j][:f] and pt[i][f]!=pt[j][f] for i,j,f in TREE)
   gram=[];wordcost=[];oov=0;order=[];morder=[];nword=0;nnum=0;asc=0;npair=0;ntri=0;nrep=0
   for body in pt:
    for j in range(3,len(body)):
     a,b,c,d=body[j-3:j+1];gram.append(float(lp[((a*30+b)*30+c)*30+d]))
    ws=[w for w in ''.join(alphabet(30)[x] for x in body).split(' ')[1:-1] if w];nword+=len(ws);nnum+=sum(w in NUMLEX for w in ws);ts=[tuple(ws[j:j+3]) for j in range(max(0,len(ws)-2))];ntri+=len(ts);nrep+=len(ts)-len(set(ts))
    for w in ws:
     wordcost.append(-math.log((un[w]+.1)/(N+.1*(V+1))));oov+=len(w) if un[w]==0 else 0
    for u,v in zip(ws,ws[1:]):
     npair+=1;asc+=u<=v;p=(un[v]+.1)/(N+.1*(V+1));a=r['word_alpha'];order.append(math.log((bi[u,v]+a*p)/(un[u]+a)/p));x,y=symbol(u),symbol(v);p=(mu[y]+.1)/(MN+.1*(MV+1));a=r['morph_alpha'];morder.append(math.log((mb[x,y]+a*p)/(mu[x]+a)/p))
   f=dict(score=math.fsum(gram),unigram_cost=math.fsum(wordcost),oov_chars=oov,llr=math.fsum(order)/max(1,npair),morph_llr=math.fsum(morder)/max(1,npair),numeric_fraction=nnum/max(1,nword),repeat_trigram_fraction=nrep/max(1,ntri),ascending_pair_fraction=asc/max(1,npair))
   expected=packet['features'];pairs=[(f[k],expected[k]) for k in ['score','unigram_cost','oov_chars','numeric_fraction','repeat_trigram_fraction','ascending_pair_fraction']]+[(f['llr'],expected['llr'][str(r['word_alpha'])]),(f['morph_llr'],expected['morph_llr'][f"{mode}:{r['morph_alpha']}"])]
   maxerr=max(maxerr,max(abs(x-y) for x,y in pairs));assert all(abs(x-y)<1e-7 for x,y in pairs)
   accepted=f['score']>=base['ngram_floor'] and f['unigram_cost']+2*f['oov_chars']<=base['word_ceiling'] and f['numeric_fraction']<=r['numeric_cap'] and f['repeat_trigram_fraction']<=r['repeat_ceiling'] and f['ascending_pair_fraction']<=r['ascending_ceiling'] and f['llr']+r['beta']*f['morph_llr']>=r['order_floor']
   if filename=='heldout31.jsonl':assert accepted==packet['accepted']
   counts[filename,packet['kind']]+=int(accepted);rows+=1
cal=read(R/'CALIBRATION_V31_A30.json');held=read(R/'HELDOUT_V31_A30.json')
for k,c in cal['selected']['accepted'].items():assert counts['calibration31.jsonl',k]==c
for k,c in held['accepted'].items():assert counts['heldout31.jsonl',k]==c
for name,h in freeze['files'].items():assert sha(R/name)==h
for name,h in read(R/'GATE_FREEZE.json')['files'].items():assert sha(ROOT/name)==h
assert sha(R/'READABILITY_V31_A30.md')==freeze['rule_sha256'] and digest(sorted(NUMLEX))==cal['numeral_lexicon_sha256']
assert all(w in NUMLEX for w in 'nolla yksi kaksi kaksikymmentä kaksikymmentäkaksi yhdeksänsataayhdeksänkymmentäyhdeksän ensimmäinen toinen yhdestoista kahdeskymmenes'.split())
write(R/'RECHECK_V31_A30.json',dict(label='PASS',rows=rows,maximum_feature_difference=maxerr,comparison_tolerance=1e-7,exact_decisions=True,calibration_and_H_counts_match=True,A27_pins_unchanged=True,seconds=time.monotonic()-start));prior=sum(json.loads(x)['seconds'] for x in (R/'MACHINE.jsonl').read_text().splitlines() if json.loads(x)['stage'].startswith('stage4'));assert prior+time.monotonic()-start<=900
charge('stage4_independent_audit',time.monotonic()-start);checkpoint('stage4_independent_audit_complete',rows=rows,max_feature_difference=maxerr)
