"""Streaming canonical menu entries and deterministic1009 decoys."""
from fw1009_common import *
from fw1009_tree import tuples,census

def stream_unique(rows,shape=SHAPES['A4']):
 # All consumers here use A4 and cells proven to have only tier C tuples.
 # Each projected prefix includes every next fork letter it can constrain.
 # Thus two rows with the same projected prefix have identical future domains.
 # Keeping the first row in each such branch preserves the original first
 # lexicographic positional representative, without enumerating its duplicates.
 from fw1009_tree import supported
 c=census(rows,shape);assert c['A']==c['B']==0
 assert all(n>f for n,f in zip(shape,OPEN))
 n,support=supported(rows,shape=shape);lookup={r['line']:r for r in rows}
 if not n:return
 domains=[frozenset(support.get(b,()))for b in range(9)];compat={};forks={(i,j):f for i,j,f in TREE}
 def next_domain(b,c,row):
  f=forks[b,c];sig=(c,f,row['text'][:f+1])
  if sig not in compat:compat[sig]=frozenset(k for k in domains[c]if lookup[k]['text'][:f]==row['text'][:f]and lookup[k]['text'][f]!=row['text'][f])
  return compat[sig]
 def grow(b,ds,chosen,strings):
  if b==9:
   assert len({lookup[k]['runo']for k in chosen})>1
   yield dict(id='C:'+':'.join(map(str,chosen)),tier='C',lines=chosen,runos=[lookup[k]['runo']for k in chosen],prefixes=strings);return
  seen=set()
  for k in sorted(ds[b]):
   row=lookup[k];ss=row['text'][:shape[b]]
   if ss in seen:continue
   seen.add(ss);nd=ds.copy();ok=True
   for j in range(b+1,9):
    nd[j]=ds[j]&next_domain(b,j,row)
    if not nd[j]:ok=False;break
   if ok:yield from grow(b+1,nd,chosen+[k],strings+[ss])
 yield from grow(0,domains,[],[])

def oracle():
 from fw1009_tree import prefix
 cases=[]
 for arm in ['KAL_FI_R2_A27','KAL_FI_R1_A27','KANTELETAR_R2_A30']:
  a=next(a for a in read(OLD/'MENU1004.json')['arms']if a['arm']==arm);rows=read(OG/f"windows_{a['source']}_{a['representation']}_{a['A']}.json");lookup={r['line']:r for r in rows};base=read(OG/f'menu_{arm}.json')['real']
  for j in [0,13,97]:
   small=[lookup[k]for k in base[j]['lines']];orig,c,v=prefix(small,100000);fast=list(stream_unique(small));assert orig==fast;cases.append(dict(arm=arm,index=j,distinct=len(fast),positional=c['total']))
  fast=list(itertools.islice(stream_unique(rows),1000));orig,c,v=prefix(rows,1000);assert fast==orig;cases.append(dict(arm=arm,prefix=1000,exact_canonical_representatives=True))
 # Authenticate the already generated remainder against the new iterator.
 expected=read(G/'menu_KANTELETAR_REMAINDER.json')['real'];rows=read(OG/'windows_KANTELETAR_R2_30.json');got=[(rank,e)for rank,e in enumerate(stream_unique(rows),1)if rank>=7608];assert len(got)==len(expected)
 for(rank,e),ref in zip(got,expected):assert ref['rank']==rank and e['lines']==ref['lines']and e['prefixes']==ref['prefixes']
 D2=read(G/'menu_KANTELETAR_REMAINDER.json')['D2'];enrows=read(ROOT/'results/marathon72_1002_20261104/generated/windows_KAL_EN_R0_30.json');refs={e['rank']:e for e in D2}
 for rank,e in enumerate(stream_unique(enrows),1):
  if rank in refs:assert e['lines']==refs[rank]['lines']and e['prefixes']==refs[rank]['prefixes']
  if rank>=max(refs):break
 write(R/'STREAM_ORACLE1009.json',dict(passed=True,cases=cases,natural_D2_canonical_entries_checked=len(D2),complete_kanteletar_remainder_entries=len(expected),preserves_original_order_and_first_representatives=True,proof='In A4 each projected prefix contains all its fork letters; equal projected prefixes induce identical future domains. With zero tierA/B tuples, tierC cannot depend on chosen sourcepositions. Keep first equal-prefix row at each DFS branch.'))


def d1_entry(e,A,seed,forbidden=(),forbidden_digests=()):
 seen=forbidden if isinstance(forbidden,(set,frozenset))else set(forbidden)
 while True:
  letters=list(ALPH[A].strip());random.Random(seed).shuffle(letters);tr=dict(zip(ALPH[A].strip(),letters));tr[' ']=' '
  strings=[''.join(tr[c]for c in s)for s in e['prefixes']]
  if tuple(strings)not in seen and strings!=e['prefixes']and digest(strings)not in forbidden_digests:break
  seed+=1
 assert pattern(''.join(strings))==pattern(''.join(e['prefixes']))
 return dict(id='D1:'+e['id'],kind='D1',parent=e['id'],seed=seed,prefixes=strings)

if __name__=='__main__':oracle()
