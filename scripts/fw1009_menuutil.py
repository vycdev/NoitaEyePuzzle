"""Streaming canonical menu entries and deterministic1009 decoys."""
from fw1009_common import *
from fw1009_tree import tuples,census

def stream_unique(rows,shape=SHAPES['A4']):
 # Frozen source cells have A=B=0. Iterate lexicographic positional tuples,
 # retaining precisely the first occurrence of each projected crib.
 lookup={r['line']:r for r in rows};seen=set();pool={};intern={}
 def sid(s):
  if s not in intern:intern[s]=len(intern)
  return intern[s]
 for ls in tuples(rows,shape):
  if len({lookup[k]['runo']for k in ls})<=1:continue
  ss=[lookup[k]['text'][:n]for k,n in zip(ls,shape)];sig=tuple(map(sid,ss))
  if sig in seen:continue
  seen.add(sig)
  yield dict(id='C:'+':'.join(map(str,ls)),tier='C',lines=ls,runos=[lookup[k]['runo']for k in ls],prefixes=ss)

def d1_entry(e,A,seed,forbidden=()):
 seen=set(forbidden)
 while True:
  letters=list(ALPH[A].strip());random.Random(seed).shuffle(letters);tr=dict(zip(ALPH[A].strip(),letters));tr[' ']=' '
  strings=[''.join(tr[c]for c in s)for s in e['prefixes']]
  if tuple(strings)not in seen and strings!=e['prefixes']:break
  seed+=1
 assert pattern(''.join(strings))==pattern(''.join(e['prefixes']))
 return dict(id='D1:'+e['id'],kind='D1',parent=e['id'],seed=seed,prefixes=strings)
