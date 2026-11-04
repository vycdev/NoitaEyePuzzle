"""Fresh owner gates for natural one-passage tolerant puzzle windows."""
from tt1015_common import *
from tt1015_search import call,cost
from tq1011_models import encode
from tq1011_nulls import null904
from tq1011_certificate import certificate,passes
from tq1011_packet import witnesses
from tq1011_source import validate_framing
import unicodedata

def freeze():
 clock('stage4_freeze_before');m=read(R/'MENU1015.json');assert m['mode']=='NEW_TOLERANT_WINDOWS'
 f=dict(menu_sha256=sha(R/'MENU1015.json'),model='M61_A4',shape=SHAPES[188],e=1,orthography={27:['vw','ck'],30:['vw','ck','aäå','oö']},cap_seconds=60,witness_limit=10000,binary_sha256=sha(G/'engine'),checker_sha256=sha(ROOT/'scripts/tq1011_certificate.py'),books_sha256=sha(R/'RESERVATIONS1015.json'),alphabets=[a['A']for a in m['arms']if a['D2']>=a['required_D2']],plants=4,wrong_entries=20,nulls_per_plant=2,negative_calls_per_alphabet=248,success='>=3/4 selected texts at98percent plus every difference certified; all248negative calls exhaustive EMPTY; any capped/unrun negative fails; no retry',source='Four reserved books/alphabet; representation follows a seeded real-menu entry. One contiguous4096-character represented book interval per plant; starts are within that interval. Two natural starts sharing exactly two initial letters anchor prefix pools for the nine contiguous body windows. Choose unused source starts from each required24/20/9/5prefix pool when possible, otherwise reuse a start. Report the actual number of distinct starts. These are one-interval contiguous-window controls; no strict tierA or nine-nonoverlapping-passage claim.',errors='One paid change per path before physical encryption. Each body receives one paid change at its final opening fork24,5,9or20; the corrected siblings have distinct actual letters. Original source guesses remain unedited. All nine actual bodies have the exact933opening tree.',source_limit='At most100seeded4096-character intervals/book, fixed stream, first eligible two-start pair. Failure records external source-law support shortage; no synthetic motif substitute.',seeds=dict(source='1015500000+100A+i',key='1015510000+100A+i',error='1015520000+100A+i',null='1015600000+100A+4i+k'),selection='lexicographic(keyword,naming) over every returned parent witness across21guesses; no language score',sealing='all outputs/alphabet sealed before answers read; procedural same-executor seal, not OS/human isolation',gate_budget_seconds=1800,scripts={str(p.relative_to(ROOT)):sha(p)for p in [ROOT/'scripts/tt1015_gate.py',ROOT/'scripts/tt1015_search.py',ROOT/'scripts/tt1015_common.py']})
 f.update(framing='nine933reset bodies;dropc0',lengths=L,initial_deck='free83-card bijective naming',keyword_domain='fullA*A;729atA27;900atA30',positive_cap='Complete selected physical witness within60seconds may pass; unfinished positive enumeration is reported without uniqueness credit; any negative cap fails',source_start_rule='maximal raw a-z/äöå word starts mapped through the selected representation; duplicate normalized offsets removed',eye_run_sha256=sha(R/'EYE_RUN1015.json'))
 write(R/'GATE1015.json',f);clock('stage4_freeze_checkpoint',alphabets=f['alphabets'])

def plant(book,A,rep,i):
 seed=1015500000+100*A+i;rng=random.Random(seed);bp=G/'books'/f'pg{book}.txt';spec=next(b for b in read(R/'RESERVATIONS1015.json')['books']if b['book']==book);assert sha(bp)==spec['raw_sha256'];raw=bp.read_text(encoding='utf-8-sig');lo=re.search(r'\*\*\* START OF .*?\*\*\*',raw).end();hi=re.search(r'\*\*\* END OF .*?\*\*\*',raw).start();raw=unicodedata.normalize('NFC',raw[lo:hi].lower())
 if rep=='R1':raw=re.sub(r'\s+',' ',raw)
 allowed=ABC[A].strip()if rep=='R2'else ABC[A];mapping=[0];chars=[]
 for c in raw:
  if c in allowed:chars.append(c)
  mapping.append(len(chars))
 text=''.join(chars);wordstarts=set()
 for match in re.finditer(r'[a-zäöå]+',raw):
  pos=mapping[match.start()]
  while pos<len(text)and text[pos]==' ':pos+=1
  if pos<len(text):wordstarts.add(pos)
 if rep=='R1':
  lead=len(text)-len(text.lstrip());text=text.strip();wordstarts={p-lead for p in wordstarts if lead<=p<lead+len(text)}
 for attempt in range(100):
  off=rng.randrange(len(text)-5000);block=text[off:off+4096];groups=collections.defaultdict(list)
  # Every start is a literal contiguous represented source window. The
  # representation and block interval are frozen independently of Eye values.
  starts=[p-off for p in sorted(wordstarts)if off<=p and p+max(L)<=off+len(block)];rng.shuffle(starts);pair=None
  for pos in starts:
   key=block[pos:pos+2]
   for old in groups[key]:
    if block[old+2]!=block[pos+2]:pair=(old,pos);break
   if pair:break
   groups[key].append(pos)
  if pair:break
 else:return None
 s,t=pair;used=set()
 def choose(prefix):
  candidates=[p for p in starts if block[p:p+len(prefix)]==prefix]
  candidate=next((p for p in candidates if p not in used),candidates[0]);used.add(candidate);return candidate
 positions=[choose(block[s:s+24])for _ in range(3)]+[None]*6
 for body in [6,7,8]:positions[body]=choose(block[t:t+20])
 positions[4]=choose(block[t:t+9]);positions[3]=choose(block[t:t+5]);positions[5]=choose(block[t:t+5])
 pt=[[ABC[A].index(c)for c in block[p:p+n]]for p,n in zip(positions,L)];base=[b[:n]for b,n in zip(pt,SHAPES[188])];erng=random.Random(1015520000+100*A+i)
 def change(body,pos,forbidden):
  old=pt[body][pos];new=erng.choice([a for a in range(A)if cost(old,a,A,True)and a not in forbidden]);pt[body][pos]=new;return new
 for bodies,p in [([0,1,2],24),([6,7,8],20)]:
  taken=set()
  for body in bodies:taken.add(change(body,p,taken))
 taken={pt[6][5]}
 for body in [3,5]:taken.add(change(body,5,taken))
 change(4,9,{pt[6][9]})
 assert all(sum(cost(a,z,A,True)for a,z in zip(row,pt[b]))==1 for b,row in enumerate(base));validate_framing(pt)
 kr=random.Random(1015510000+100*A+i);w=[kr.randrange(A),kr.randrange(A),0,0];q=list(range(83));kr.shuffle(q);ct=encode('M61_A4',w,q,pt,A);validate_framing(ct);assert all(a!=b for row in ct for a,b in zip(row,row[1:]))
 return dict(A=A,w=w,q=q,text=pt,book=book,representation=rep,source_interval=[off,off+4096],positions=[off+p for p in positions],distinct_starts=len(set(positions)),base_crib=base,actual_crib=[b[:n]for b,n in zip(pt,SHAPES[188])],attempt=attempt),ct

def main():
 clock('stage4_gate_before');f=read(R/'GATE1015.json');p=read(R/'GATE_PUSHED1015.json');assert p['pushed']and p['gate_sha256']==sha(R/'GATE1015.json');assert f['menu_sha256']==sha(R/'MENU1015.json')and f['eye_run_sha256']==sha(R/'EYE_RUN1015.json')
 for path,h in f['scripts'].items():assert sha(ROOT/path)==h,path
 books=read(R/'RESERVATIONS1015.json')['books'];m=read(R/'MENU1015.json');arms=[];start=time.monotonic();write(R/'GATE_RESULT1015.json',dict(arms=[]))
 for A in f['alphabets']:
  arm=next(a for a in m['arms']if a['A']==A);real=read(ROOT/arm['path'])['real'];jobs=[];answers=[];certs=[];blocker=None
  for i,book in enumerate([b for b in books if b['A']==A]):
   rng=random.Random(1015530000+100*A+i);example=rng.choice(real);built=plant(book['book'],A,example['representation'],i)
   if built is None:blocker='No eligible two-start contiguous interval in100frozen draws';break
   ans,ct=built;trueidx=rng.randrange(21);wrong=rng.sample(real,20);guesses=[[[ABC[A].index(c)for c in s[:n]]for s,n in zip(e['prefixes'],SHAPES[188])]for e in wrong];guesses.insert(trueidx,ans['base_crib']);ans['trueidx']=trueidx
   ap=G/'answers'/f'GATE1015_A{A}_{i}.json';write(ap,ans);answers.append(dict(path=str(ap.relative_to(ROOT)),sha256=sha(ap)))
   parents=[(f'p{i}',ct)]
   for k in range(2):
    nul,cert=null904(ct,1015600000+100*A+4*i+k);certs.append(dict(plant=i,null=k,**cert))
    if nul is None:blocker='Frozen structural null builder cannot produce nonidentity matched parent';break
    parents.append((f'n{i}_{k}',nul))
   if blocker:break
   for tag,cipher in parents:
    for j,known in enumerate(guesses):jobs.append(dict(name=f'GATE1015_A{A}_{tag}_m{j:02d}',A=A,plant=i,tag=tag,index=j,ct=cipher,crib=known))
  write(G/f'GATE1015_A{A}_jobs.json',jobs);write(R/f'GATE_INPUT_SEAL1015_{A}.json',dict(answers=answers,jobs_sha256=sha(G/f'GATE1015_A{A}_jobs.json'),blocker=blocker));write(R/f'GATE_NULL_CERTIFICATES1015_{A}.json',certs);rows=[]
  if not blocker:
   for j in jobs:
    if time.monotonic()-start+60>1800 or elapsed()+60+1200>12000:break
    s,h=call(j['name'],A,j['ct'],j['crib'],e=1,orth=True,cap=60);row=dict(plant=j['plant'],tag=j['tag'],index=j['index'],**s);rows.append(row);append(G/'gate_rows.jsonl',row)
  write(R/f'GATE_OUTPUT_SEAL1015_{A}.json',dict(sealed_before_answer_read=True,outputs=[dict(name=r['name'],sha256=r['output_sha256'])for r in rows]));grades=[];neg=[]
  for i in range(4):
   if i>=len(answers):grades.append(dict(plant=i,passed=False,reason=blocker));continue
   ans=read(ROOT/answers[i]['path']);hs=[]
   for r in rows:
    if r['tag']==f'p{i}':hs += [dict(call=r['name'],**h)for h in witnesses(G/'outputs'/(r['name']+'.jsonl'))]
    if r['plant']==i and(r['tag']!=f'p{i}'or r['index']!=ans['trueidx']):neg.append(r)
   hs.sort(key=lambda h:(h['w'],h['q']));cert=None
   if hs:cert=certificate(hs[0],ans,next(j['ct']for j in jobs if j['name']==hs[0]['call']),A)
   grades.append(dict(plant=i,passed=bool(cert and passes(cert)),certificate=cert,selected_call=hs[0]['call']if hs else None))
  passed=not blocker and len(rows)==252 and sum(g['passed']for g in grades)>=3 and len(neg)==248 and all(r['status']=='EMPTY'and r['exhaustive']for r in neg)
  result=dict(id=arm['id'],A=A,passed=passed,blocker=blocker,calls=len(rows),grades=grades,plant_passes=sum(g['passed']for g in grades),negative_calls=len(neg),negative_keys=sum(r['hits']for r in neg),negative_caps=sum(not r['exhaustive']for r in neg),negative_empty=sum(r['status']=='EMPTY'and r['exhaustive']for r in neg),complete=len(rows)==252);arms.append(result);write(R/'GATE_RESULT1015.json',dict(arms=arms));clock('stage4_gate_alphabet_checkpoint',A=A,passed=passed,plants=result['plant_passes'],negative_keys=result['negative_keys'],negative_caps=result['negative_caps'],blocker=blocker)
 write(R/'GATE_ADMISSION1015.json',dict(mode='FRESH_CONTIGUOUS_GATE',authorized=[a['id']for a in arms if a['passed']],gate_sha256=sha(R/'GATE1015.json'),gate_result_sha256=sha(R/'GATE_RESULT1015.json')));clock('stage4_checkpoint',authorized=[a['id']for a in arms if a['passed']])
if __name__=='__main__':freeze()if '--freeze'in sys.argv else main()
