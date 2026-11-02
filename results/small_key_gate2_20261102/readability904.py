"""T-only lexical models, prefix-monotone costs, and unchanged759 Gibbs."""
from filler904 import *
P=C.c_void_p
LIB=C.CDLL(str(G/'source759.dylib'));LIB.sample759.argtypes=[C.c_int,C.c_int,P,P,P,P,C.c_int,P,C.c_int,P,C.c_uint64,P]
PL=read(G/'OPENINGS.json');PLANARR=[np.ascontiguousarray(PL[k],np.int32) for k in ['ids','neq','clauses']]
MODELS={}
def models(A):
 if A not in MODELS:
  texts=[(O/f'text{bid}.txt').read_text().split() for bid in SETS[A]['T']]
  counts=collections.Counter(w for ws in texts for w in ws);lex=set(read(O/f'lex{A}.json'));assert set(counts)==lex
  pairs=collections.Counter((a,b) for ws in texts for a,b in zip(ws,ws[1:]));total=sum(counts.values());V=len(counts)
  MODELS[A]=dict(lp=np.load(O/f'lm{A}.npy'),counts=counts,pairs=pairs,total=total,V=V,lex=lex,unknown_cost=math.log((total+.1*(V+1))/.1))
 return MODELS[A]
def gibbs(A,seed):
 m=models(A);ids,neq,clauses=PLANARR;vals=np.empty(len(PL['groups']),np.int32);offs=np.array(OFF,np.int32);lens=np.array(L,np.int32)
 for attempt in range(100):
  rc=LIB.sample759(A,len(vals),ids.ctypes.data,offs.ctypes.data,lens.ctypes.data,neq.ctypes.data,len(neq),clauses.ctypes.data,0,m['lp'].ctypes.data,seed+1000000*attempt,vals.ctypes.data);assert rc==0
  pt=split(vals[ids].tolist())
  if not any(pt[i][t:t+24]==pt[j][t:t+24] for i,j,f in TREE for t in range(f+1,min(L[i],L[j])-23)):return pt,attempt+1
 raise RuntimeError('Gibbs no24 retry cap')
def features(pt,A):
 m=models(A);abc=alphabet(A);ll=0.;oov=0;knownlong=0;closed=0;nt=0;uni=0.;bi=0.;unk=0
 for body in pt:
  s=np.asarray(body,np.int64);ix=((s[:-3]*A+s[1:-2])*A+s[2:-1])*A+s[3:];ll+=float(m['lp'][ix].sum());prev=None
  for w in ''.join(abc[x] for x in body).split(' ')[1:-1]:
   if not w:continue
   n=len(w);closed+=n;nt+=1;c=m['counts'].get(w,0)
   if not c:oov+=n;unk+=1
   elif n>=4:knownlong+=n
   u=math.log((m['total']+.1*(m['V']+1))/(c+.1));uni+=u
   # Interpolated word-bigram; conditioning and every weight are T-only.
   prob=(c+.1)/(m['total']+.1*(m['V']+1))
   if prev is not None:prob=(m['pairs'].get((prev,w),0)+10*prob)/(m['counts'].get(prev,0)+10)
   bi-=math.log(prob);prev=w
 return dict(score=ll,oov_chars=oov,long_known_chars=knownlong,closed_chars=closed,closed_tokens=nt,unknown_tokens=unk,unigram_cost=uni,bigram_cost=bi)
# A finite family fixed before C observations. All numerators are nonnegative
# monotone sums; ratios admit sound prune numerator > threshold*1027.
CANDIDATES=[dict(name='unigram_plus2_oov',base='unigram_cost',gamma=2.,ratio=False),dict(name='bigram_plus2_oov',base='bigram_cost',gamma=2.,ratio=False)]
for base in ['unigram_cost','bigram_cost']:
 for gamma in [0.,.5,1.,4.]:
  for ratio in [False,True]:CANDIDATES.append(dict(name=base+'_oov'+str(gamma)+('_perchar' if ratio else ''),base=base,gamma=gamma,ratio=ratio))
CANDIDATES += [dict(name='oov_characters',base='oov_chars',gamma=0.,ratio=False),dict(name='negative_long_known_chars',base='long_known_chars',gamma=0.,ratio=False,negative=True)]
def metric(f,c):
 v=f[c['base']]+c['gamma']*f['oov_chars']
 if c.get('negative'):v=-v
 return v/max(1,f['closed_chars']) if c['ratio'] else v
def accepts(f,rule):return f['score']>=rule['ngram_floor'] and metric(f,rule['candidate'])<=rule['word_ceiling']
def run():
 checkpoint('stage2_calibration_before');t=time.monotonic();rows=[]
 for A in [27,30]:
  for kind in ['NATURAL','NONE']:
   for i in range(384):
    assert time.monotonic()-t<580,'10 minute stage2 machine cap'
    seed=904100000+A*100000+i+(10000 if kind=='NONE' else 0);bid=SETS[A]['C'][i%3]
    if kind=='NATURAL':p=natural(A,bid,seed);pt=p['plaintext'];attempts=p['attempts']
    else:pt,attempts=gibbs(A,seed);p=dict(plaintext=pt)
    row=dict(A=A,kind=kind,index=i,seed=seed,book=bid if kind=='NATURAL' else None,attempts=attempts,plaintext_hash=digest(pt),**features(pt,A));rows.append(row)
    with (G/'calibration_packets.jsonl').open('a') as f:f.write(canon(dict(row=row,packet=p))+'\n')
   print('C',A,kind,'elapsed',round(time.monotonic()-t,2),flush=True)
 rules={};diagnostics={}
 for A in [27,30]:
  tr=[r for r in rows if r['A']==A and r['kind']=='NATURAL'];nu=[r for r in rows if r['A']==A and r['kind']=='NONE'];floor=min(r['score'] for r in tr);opts=[]
  for order,c in enumerate(CANDIDATES):
   vals=sorted(metric(f,c) for f in tr)
   for allowed in [0,1]:
    ceil=vals[-1-allowed];rule=dict(candidate=c,word_ceiling=ceil,ngram_floor=floor)
    rej=sum(not accepts(r,rule) for r in tr);acc=sum(accepts(r,rule) for r in nu);opts.append(dict(order=order,allowed_rejections=allowed,natural_rejections=rej,NONE_accepted=acc,**rule))
  selected=min(opts,key=lambda x:(x['NONE_accepted'],x['natural_rejections'],x['order']));rules[str(A)]=selected;diagnostics[str(A)]=opts
 out=dict(rows=rows,rules=rules,candidate_diagnostics=diagnostics,pass_calibration=all(r['NONE_accepted']==0 and r['natural_rejections']<=1 for r in rules.values()),seconds=time.monotonic()-t,choice='min NONE acceptance, then natural rejection, then predeclared candidate order; max or second-max natural threshold; 4gram floor=min natural C score')
 write(R/'CALIBRATION.json',out)
 # Save only T-derived counts needed by the native prune, no H/P data.
 for A in [27,30]:
  m=models(A);write(G/f'word_model{A}.json',dict(counts=dict(m['counts']),total=m['total'],V=m['V'],pairs=[(a,b,c) for (a,b),c in m['pairs'].items()]))
 text='''# Frozen natural-window readability rule — step904

Frozen after calibration C and before any H packet is generated or scored. Whole packet requires legal full decoding, T-trained conditional four-gram sum (1,000 terms, body resets) >= floor, and the selected T-only word metric <= ceiling. Only tokens between two observed spaces in a body count; leading/trailing fragments are ignored. Word unigram uses add0.1 and the complete T lexicon plus one unknown bucket. Word bigram interpolates with context mass10. Unknown token cost includes gamma times its character length. A per-character metric divides by closed token characters (minimum denominator1). Negative long-known-character metric, if selected, counts only T-lexicon tokens of length>=4.

Finite candidate family and order are in readability904.py before C sampling: unigram+2*OOV, bigram+2*OOV, then each base with gamma0,.5,1,4 and optional per-character normalization, then OOV and negative long-known coverage. Each ceiling is maximum or second maximum of384 natural C packets; choose lowest NONE acceptance, then lowest natural rejection, then candidate order. Ngram floor is minimum natural C score. C has384 natural and384 matched Gibbs NONE per alphabet. Thresholds never move after H. H pass per alphabet: natural rejection<=5/512 and NONE acceptance<=1/512. Word-salad is report-only.

A completed-word cost is nonnegative and never decreases. Cost>ceiling is a sound prune for unnormalized costs. For ratios, cost>ceiling*1027 is a sound (looser) prefix prune. For negative long-known coverage, count+remaining character capacity bounds the maximum attainable coverage. Ngram prune is sound since every future log probability<=0. Incomplete word tokens incur no cost until a closing space. Bodies reset word context. Every decoder candidate has the same framing and thresholds.

Natural fill uses one book per packet and word-aligned exact windows. Shared opening tree only after two logged full-REAL constructions failed; no late passage/site constraints are imposed. Every character is inside a verbatim normalized-book window; short header windows can be lexical fragments, so this does not assert continuous prose or semantic coherence. Matched NONE uses unchanged759 32-sweep Gibbs with T four-gram LM on exactly the same openings-only equality and fork plan. Salad uses frequency draws of T words on that plan.

Choices with Eye facts exposed: B2 law,83-card bank,6-symbol keyword, delayed3 interface,A27/A30 alphabets,nine lengths98/102/117/101/136/123/118/119/113, opening tree(all nine2,six5,four9,E4/W4/E5 20,E1/W1/E2 24), inherited REAL plans attempted before fallback, natural filler window rules, finite metric family, book split, sample sizes, calibration/heldout gates. No raw Eye data read/hash/fit. No family weight moves.

'''
 for A in [27,30]:text+=f"A{A}: "+canon(rules[str(A)])+'\n\n'
 (R/'READABILITY.md').write_text(text)
 write(R/'READABILITY_FREEZE.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),rule_sha256=sha(R/'READABILITY.md'),rules=rules,pins={str(p.relative_to(R)):sha(p) for p in [R/'readability904.py',R/'filler904.py',R/'CALIBRATION.json',G/'OPENINGS.json']},heldout_touched=False))
 charge('stage2_calibration',time.monotonic()-t);checkpoint('stage2_calibration_complete',rules=rules)
if __name__=='__main__':run()
