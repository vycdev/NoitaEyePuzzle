"""Independent physical decoder/encoder and sealed accepted-set recount.
No production engine, action-expander, generator or language scorer imports.
Absence of omitted candidates relies on the exhaustively controlled frozen engine;
this collector checks coverage arithmetic, all recorded keys/texts and grading.
"""
from a30_legal_gate936_common import *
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
def recount():
 clock('independent_recount_before');start=time.monotonic();rows=[]
 try:
  for row in read(R/'REPLAY.json')['rows']:
   op=G/row['output'];assert sha(op)==row['output_sha256'];out=read(op);old=ROOT/'results/short_rule_map_screen_20261102';mr=next(r for r in read(old/'EQ_INPUT_COMMITMENT.json')['rows']if r['rule']==row['rule']and r['kind']=='PLANT');inp=read(old/'generated'/mr['input']);historical=read(old/'generated'/f'eq/outputs/{mr["case"]}.json')['baseline']['hits']
   sig=lambda hs:sorted((digest(h['key']),digest(h['plaintext']))for h in hs)
   assert sig(out['hits'])==sig(historical);n=checkhits(inp,out['hits'],row['rule']);rows.append(dict(stage=0,case=mr['case'],rule=row['rule'],agreement=True,**n))
  seal=read(R/'PILOT_SEAL.json');manifest=read(R/'PILOT_INPUTS.json');fr=read(R/'PILOT_FREEZE.json');assert len(seal['outputs'])==len(manifest['rows'])==8;grades=[]
  for row in manifest['rows']:
   sr=next(s for s in seal['outputs']if s['case']==row['case']);op=G/sr['output'];assert sha(op)==sr['sha256'];out=read(op);ip=G/row['input'];assert sha(ip)==sr['input_sha256']==row['input_sha256'];inp=read(ip);fixed=inp['supplied'][:fr['supplied_symbols']]+[-1]*(6-fr['supplied_symbols']);expected=countwords(inp['labels'],tuple(fixed));assert out['expected_words']==expected;complete=not bool(out['stats']['capped']);assert not complete or out['stats']['tested']==expected
   n=checkhits(inp,out['hits'],row['rule']);assert out['stats']['complete_legal']==n['accepted_keys'];ap=G/row['answer'];assert sha(ap)==row['answer_sha256'];answer=read(ap)
   if row['kind']=='PLANT':
    assert physical(answer['plaintext'],answer['key'],row['rule'])==inp['ciphertext'],'PLANTED_WITNESS';assert any(h['key']==answer['key']and h['plaintext']==answer['plaintext']for h in out['hits']),'PLANTED_KEY_DROPPED'
   correct=[sum(x==y for x,y in zip(sum(h['plaintext'],[]),sum(answer['plaintext'],[])))for h in out['hits']]if row['kind']=='PLANT'else[]
   exact=bool(correct)and min(correct)==1027;recovered=bool(correct)and min(correct)>=1007;loose=(bool(correct)and not recovered)if row['kind']=='PLANT'else bool(out['hits'])
   two=[h for h in out['hits']if h['key']['w'][:2]==inp['supplied'][:2]]
   record=dict(two_symbol_accepted_keys=len(two),two_symbol_distinct_texts=len({digest(h['plaintext'])for h in two}),one_to_two_key_ratio=len(out['hits'])/len(two)if two else None,case=row['case'],rule=row['rule'],kind=row['kind'],complete=complete,expected_words=expected,tested_words=out['stats']['tested'],seconds=out['seconds'],minimum_correct=min(correct)if correct else None,exact_plaintext=exact,recovered=recovered if row['kind']=='PLANT'else None,loose=loose,equivalence_certified=True,all_1027_reencrypted=True,**n);grades.append(record);rows.append(dict(stage=3,agreement=True,**record))
  labels={}
  forecasts=read(R/'FORECAST.json')['forecasts']
  for rule in ['B2','H3']:
   rr=[r for r in grades if r['rule']==rule];labels[rule]='LEGALITY_LOOSE'if any(r['loose']for r in rr)else'INCOMPLETE'if not all(r['complete']for r in rr)else'LEGAL_GATE_TOO_BIG'if forecasts[rule]['gate8_two_worker_hours']>44 else'LEGAL_GATE_READY'
  write(R/'PILOT.json',dict(labels=labels,rows=grades,supplied_symbols=fr['supplied_symbols'],sealed_before_grade=True,owner_gate_credit=False,eye_read=False));write(R/'RECOUNT.json',dict(label='PASS',rows=rows,total_accepted=sum(r['accepted_keys']for r in rows),characters_reencrypted=sum(r['characters_verified']for r in rows),independent_decoder=True,full_absence_search='Relies on controlled frozen engine; not a second full-domain enumeration'))
 finally:charge('independent_recount',time.monotonic()-start);clock('independent_recount_checkpoint',machine_seconds=used())
if __name__=='__main__':recount()
