"""Chronological PORT source builder, same proper-root-coloring grammar.

Physical no-double lookahead only. No key redraw, copy-score selection,
plaintext scoring or decoder feedback. Exhaustion is CAP, never UNSAT.
"""
from m102_1181_models import *
from m102_1181_measure import measures,contract

def construct(name,seed,seconds=15,output=None):
 assert name in PORT;tick=time.monotonic();r=random.Random(seed);key=key_draw(name,seed);books=read(R/'SOURCES1181.json')['books'];book=books[seed%len(books)]['book'];text=(G/f'books/PG{book}.txt').read_text();counts=collections.Counter(text);weights=[.8/27+.2*counts[ABC[a]]/len(text) for a in range(27)];cc,neq=union_geometry();roots=set(sum(cc,[]));neighbors={x:set() for x in roots}
 for x,y in [*neq,*[(x,y) for row in cc for x,y in zip(row,row[1:]) if x!=y]]:neighbors[x].add(y);neighbors[y].add(x)
 trials=0;fail=collections.Counter();order=PORT[name]
 while time.monotonic()-tick<seconds:
  trials+=1;values={};pt=[];ct=[];bad=False
  for b,row in enumerate(cc):
   ctx=();plain=[];glyphs=[];C=key['charts'][b]
   for t,x in enumerate(row):
    if reset(b,t):ctx=()
    candidates=[values[x]] if x in values else sorted((a for a in range(27) if a not in {values[y] for y in neighbors[x] if y in values}),key=lambda a:-math.log(max(1e-100,r.random()))/weights[a])
    selected=None
    for a in candidates:
     z=bank(key['bank_seed'],ctx)[a];g=key['sigma'][z if t<49 else C[z]]
     if glyphs and glyphs[-1]==g:continue
     if b==1 and t<49 and not MASK[t] and g==ct[0][t]:continue
     # A previously assigned next source root can be checked before committing
     # the present letter, including copied-block/reset boundary conditions.
     if t+1<len(row) and row[t+1] in values:
      nextctx=() if reset(b,t+1) else (ctx+(z,))[-order:];nz=bank(key['bank_seed'],nextctx)[values[row[t+1]]];ng=key['sigma'][nz if t+1<49 else C[nz]]
      if ng==g:continue
     selected=(a,z,g);break
    if selected is None:bad=True;fail['greedy_prefix_empty']+=1;break
    a,z,g=selected;values[x]=a;plain.append(a);glyphs.append(g);ctx=(ctx+(z,))[-order:]
   if bad:break
   pt.append(plain);ct.append(glyphs)
  if bad:continue
  assert encode(name,key,pt)==ct
  if any(next((t for t,(a,z) in enumerate(zip(ct[i],ct[j])) if a!=z),min(L[i],L[j]))!=f for i,j,f in TREE):fail['fork']+=1;continue
  if [a==b for a,b in zip(ct[0][:49],ct[1][:49])]!=MASK:fail['mask']+=1;continue
  counts_ct=collections.Counter(sum(ct,[]));chi=83/1027*sum(n*n for n in counts_ct.values())-1027
  if len(counts_ct)!=83 or max(counts_ct.values())>35 or chi>180:fail['support_or_flatness']+=1;continue
  ms,_=measures(ct);checks=contract(ms);assert all(checks[k] for k in ('lengths','forks','mask49','all83','no_doubles','flat'))
  obj=dict(name=name,seed=seed,book=book,key=key,plaintext=pt,ciphertext=ct,metrics=ms,trials=trials,source='Chronological proper-root coloring with0.8uniform+0.2public-book weights and physical no-double lookahead. No core score or decoder selection.')
  if output:write(output,obj)
  return dict(verdict='WITNESS',seconds=time.monotonic()-tick,trials=trials,failures=dict(fail),artifact=pin(output) if output else None,metrics=ms),obj
 return dict(verdict='CAP',seconds=time.monotonic()-tick,trials=trials,failures=dict(fail)),None

def pairs(name,out):
 rows=[];base=1181118000+100*list(PORT).index(name)
 for i in range(8):
  path=G/f'answers/a2port_{name}_{i}.json';res,obj=construct(name,base+i,15,path)
  if obj is None:rows.append(dict(seed=base+i,status='CAP',source_result=res));continue
  negative=encode(name,obj['key'],obj['plaintext'],commuting=True);nm,_=measures(negative);raw=raw_encode(name,obj['key'],obj['plaintext']);assert all(raw[i][s:s+n]==raw[j][u:u+n] for i,s,j,u,n in COPIES);pm=obj['metrics'];rows.append(dict(seed=base+i,null_seed=1181158000+100*list(PORT).index(name)+i,status='COMPLETE',positive=pm,null=nm,pass_pair=pm['S_core']>0 and pm['S_core']>nm['S_core'],plant=pin(path),planted_raw_copy_pairs_preserved=18))
  write(out,dict(name=name,verdict='IN_PROGRESS',passing=sum(x.get('pass_pair',False) for x in rows),pairs=rows))
 passed=sum(x.get('pass_pair',False) for x in rows);write(out,dict(name=name,verdict='PASS' if passed>=6 else 'FAIL' if all(x['status']=='COMPLETE' for x in rows) else 'CAP',passing=passed,pairs=rows,source_revision='Prospective complete fresh8pair repeat after initial source-construction caps; prior records retained, same classifier and threshold.'))
if __name__=='__main__':
 if sys.argv[1]=='pairs':pairs(sys.argv[2],sys.argv[3])
 else:res,obj=construct(**read(sys.argv[1]));write(sys.argv[2],res)
