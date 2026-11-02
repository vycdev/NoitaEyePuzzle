"""Independent physical decoder/encoder and sealed accepted-set recount.
No production engine, action-expander, generator or language scorer imports.
Absence of omitted candidates relies on the exhaustively controlled frozen engine;
this collector checks coverage arithmetic, all recorded keys/texts and grading.
"""
from a30_speed942_common import *
def physical(packet,key,rule,decrypt=False):
 A=key['A'];w=key['w'];assert A==30 and len(w)==6 and all(type(v)is int and 0<=v<A for v in w);assert 1<=key['mul']<=82 and 0<=key['off']<83
 readers=[83*j//A for j in range(A)];rindex={p:j for j,p in enumerate(readers)};regions=[readers[:14],[p for p in range(83)if p not in rindex][:13]];reflections=[]
 for a in range(A):
  trans=list(range(83))
  for sites in regions:
   n=len(sites);pairs=[]
   if rule=='B2':
    occupied=set()
    for j in range(n):
     x=(w[(a+1)%6]+j)%n;y=(a+w[a%6]-x)%n
     if x==y or x in occupied or y in occupied:continue
     pairs.append((x,y));occupied.update((x,y))
     if len(pairs)==3:break
   elif rule=='H3':
    line=list(range(n))
    for turn in range(3):
     for marker,amount in [(n-2,(a+w[turn])%3+1),(n-1,(a+w[turn+3])%4+1)]:
      at=line.index(marker);line.remove(marker);line.insert((at+amount)%(n-1),marker)
     l,r=sorted((line.index(n-2),line.index(n-1)));line=line[r+1:]+line[l:r+1]+line[:l]
    pairs=list(zip(line[:6:2],line[1:6:2]))
   elif rule=='T1':
    ranks=[]
    for j in range(n):ranks.append((math.gcd(j+1,a+w[a%6]+1),(j+w[(a+1)%6])%n,j))
    line=[z[2]for z in sorted(ranks)];pairs=[(line[j],line[j+1])for j in (0,2,4)]
   elif rule=='H2':
    line=list(range(n))
    for _ in range(1+(a+w[a%6])%12):
     old=line[:];line=[];half=(n+1)//2
     for j in range(half):
      line.append(old[j])
      if j+half<n:line.append(old[j+half])
    pairs=[(line[j],line[j+1])for j in (0,2,4)]
   elif rule=='B3':
    size=n+(n%2);ring=[1+(a+w[a%6]+j)%(size-1)for j in range(size-1)];line=[0]+ring;flat=[]
    for j in range(size//2):
     x,y=line[j],line[size-1-j]
     if x<n and y<n:flat.extend((x,y))
    flat.extend(x for x in range(n)if x not in flat);pairs=[(flat[j],flat[j+1])for j in (0,2,4)]
   elif rule=='L1':
    def reversed_bits(j):
     number=j^((a+w[a%6]+w[0])%16);value=0
     for bit in range(4):value+=((number>>bit)&1)<<(3-bit)
     return value
    line=sorted(range(n),key=lambda j:(reversed_bits(j),j));pairs=[(line[j],line[j+1])for j in (0,2,4)]
   else:raise ValueError(rule)
   for x,y in pairs:trans[sites[x]],trans[sites[y]]=sites[y],sites[x]
  reflections.append(trans)
 initial=[None]*83;site=0
 for column in sorted(range(6),key=lambda j:(w[j],j)):
  for number in range(column,83,6):initial[(key['mul']*number+key['off'])%83]=site;site+=1
 assert sorted(initial)==list(range(83));assert list(map(len,packet))==L;result=[]
 for body in packet:
  locations=initial[:];past=[];out=[]
  for v in body:
   if decrypt:
    if v not in range(83)or locations[v]not in rindex:return None
    a=(rindex[locations[v]]-sum(c+1 for c in past[-3:]))%A;out.append(a)
   else:
    assert v in range(A);a=v;target=readers[(a+sum(c+1 for c in past[-3:]))%A];out.append(locations.index(target))
   if len(past)<3:locations=[(p-1)%83 for p in locations]
   else:
    refl=reflections[past[-3]];locations=[refl[(p-1)%83]for p in locations]
   past.append(a)
  result.append(out)
 return result

def countwords(labels,fixed,A=30):
 routes=list(itertools.permutations(range(6)))
 @functools.lru_cache(None)
 def number(r,d,previous):
  if d==6:return 1
  j=routes[r][d];low=previous+int(d>0 and routes[r][d-1]>j);values=[fixed[j]]if fixed[j]>=0 else range(low,A)
  return sum(number(r,d+1,x)for x in values if low<=x<A)
 return sum(number(r,0,0)for r,m,o in labels)
def checkhits(inp,hits,rule):
 keys=set();texts=collections.defaultdict(int)
 for h in hits:
  assert digest(h['key'])not in keys,'DUPLICATE_KEY';keys.add(digest(h['key']));assert physical(inp['ciphertext'],h['key'],rule,True)==h['plaintext'],'DECODE_DISAGREEMENT';assert physical(h['plaintext'],h['key'],rule)==inp['ciphertext'],'REENCRYPT_DISAGREEMENT';texts[digest(h['plaintext'])]+=1
 return dict(accepted_keys=len(keys),distinct_texts=len(texts),text_group_sizes=sorted(texts.values()),characters_verified=1027*len(keys))
