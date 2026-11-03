"""Production domain/supplied-witness finalizer, also used by fault controls."""
def finalize_domains(dom,witness=None):
 n=83
 assert len(dom)==n and all(d and len(set(d))==len(d)and all(type(p)is int and 0<=p<n for p in d)for d in dom),'FAILED_CONTROL: invalid label domains'
 owner=[-1]*n
 def aug(c,seen):
  for p in dom[c]:
   if p in seen:continue
   seen.add(p)
   if owner[p]<0 or aug(owner[p],seen):owner[p]=c;return True
  return False
 assert all(aug(c,set())for c in range(n)),'FAILED_CONTROL: broken matching'
 if witness is not None:
  assert sorted(witness)==list(range(n)),'FAILED_CONTROL: label witness bijection'
  assert all(p in dom[c]for p,c in enumerate(witness)),'FAILED_CONTROL: true initial-label removed'
 return True
