"""Independent physical-card replay written from ENGINE_SPEC981 for step984."""
def replay(word,naming,plaintext,ciphertext,N=83,A=27):
 assert len(word)==4 and all(0<=x<A for x in word)
 assert sorted(naming)==list(range(N)) and len(plaintext)==len(ciphertext)
 moves={}
 for letter in set(x for b in plaintext for x in b):
  value=word[letter%4];reader=set(range(0,3*A,3));pull={}
  for group in [sorted(reader),[s for s in range(N)if s not in reader]]:
   size=len(group)
   route=sorted(range(size),key=lambda rank:((rank+letter+3*value)%5,(rank+2*value+letter//3)%size))
   for rank,current in enumerate(route):pull[group[current]]=group[route[(rank+1+letter%3)%size]]
  # Dnew[destination]=Dold[T(destination+1)]; invert to move each card.
  destination=[None]*N
  for site in range(N):destination[pull[(site+1)%N]]=site
  assert sorted(destination)==list(range(N));moves[letter]=destination
 count=0
 for text,observed in zip(plaintext,ciphertext):
  assert len(text)==len(observed);positions=naming[:]
  for letter,glyph in zip(text,observed):
   assert positions[glyph]==3*letter,'physical output or decoded reader differs'
   positions=[moves[letter][site]for site in positions];count+=1
 return count
