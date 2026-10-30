"""Independent replay of a supplied candidate key and TC-support certificate."""
def check(key, text, ciphertext, params):
 n=params['n']; a=params['a']; f=params['f']; m=params['m']; universe=set(range(n))
 def perm(v):return len(v)==n and set(v)==universe
 if any(key.get(x)!=params[x] for x in ('n','a','m')):return False,'parameters'
 read=key['read']; part=set(key['F']); S=key['S']; U=key['actions']; pairs=key['pairs']; deck=key['deck']
 if not (perm(deck) and perm(S) and len(read)==a and len(set(read))==a and set(read)<=part and len(part)==f and part<=universe and len(U)==a and len(pairs)==a): return False,'structure'
 if len(text)!=len(ciphertext) or len(text)!=len(params['lengths']) or [len(x) for x in text]!=params['lengths'] or [len(x) for x in ciphertext]!=params['lengths']:return False,'lengths'
 for j in range(a):
  if not perm(U[j]) or len(pairs[j])!=m:return False,'action'
  T=list(range(n))
  for x,y in pairs[j]:
   if x not in universe or y not in universe or x==y:return False,'pair'
   T[x],T[y]=T[y],T[x]
  if [S[x] for x in T]!=U[j]:return False,'recipe'
  if read[j] in [U[j][x] for x in read]:return False,'no-double'
 # Any permutation admits equal numbers of F-to-G and G-to-F crossings;
 # pairing them reverses those crossings into a within-part permutation.
 fg=[x for x in sorted(part) if S[x] not in part]
 gf=[x for x in sorted(universe-part) if S[x] in part]
 if len(fg)!=len(gf):return False,'crossing'
 base=S[:]
 for x,y in zip(fg,gf):base[x],base[y]=base[y],base[x]
 if any((x in part)!=(base[x] in part) for x in range(n)):return False,'base'
 for row,ct in zip(text,ciphertext):
  D=deck[:]
  for symbol,expected in zip(row,ct):
   if symbol not in range(a) or D[read[symbol]]!=expected:return False,'ciphertext'
   D=[D[x] for x in U[symbol]]
 return True,'legal exact reencryption'
