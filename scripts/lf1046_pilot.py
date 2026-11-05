"""Null-first four-parent opening-menu power pilot, synthetic data only."""
from lf1046_io import *
import shutil,statistics
clock('stage2_before')
assert read(R/'CONTROLS1046.json')['status']=='PASS'
write(R/'PILOT_PROTOCOL1046.json',dict(status='FROZEN_BEFORE_PLANTS',frames=FRAMES,parents_per_frame=4,nulls_per_parent=4,books=[56600,56601],A=27,
 source='1019natural-window opening trie,36exact forks and18copied34-letter windows; detach transports lengths/trie/copied coordinates byh and prepends one common outside-cipher glyph leader; enciph uses full source with firsthletters unknown.',
 menus='One true old-shape crib suffix and50distinct wrong entries sampled without replacement from the transported1013menu, excluding exact truth. The true entry is shuffled among wrong entries with seed1046204000+100*frame_index+parent.',
 seeds='source1046200000+100*f+p; key1046201000+100*f+p; wrong menu1046202000+100*f+p; null1046210000+400*f+4*p+i',
 root_information='All729keywords, free naming, exact leading equivalence reduction; no source/key/leader-letter hint. Supplied truth is graded only after all null and parent outputs are sealed.',
 pass_rule='True keyword/leading class retained in>=3of4parents AND (median wrong-entry kill>=80percent OR matched null packet survival<=25percent). A wrong entry survives if any root survives; a null packet survives if any of its51entries survives. No redraw.',
 null_law='Exact1030/959kernel and independently checked959certificate applied to suffix ct[h:], with dynamic transported body lengths/openings. Frozen original leaders prepended unchanged. Per-body histograms, no doubles,36forks, all83labels, detected blocks/borders, fixed openings/divergences and minimum changes preserved.',
 procedural_separation='Compiled counters receive numeric inputs only. Generator/controller and evaluator share filesystem, so no OS-enforced blindness or owner-gate credit claimed.'))
for bid in [56600,56601]:
 source=ROOT/f'results/marathon79_1044_20261105/generated/books/A27_{bid}.txt'
 if not source.exists():source=ROOT/f'results/marathon77_1032_20261104/generated/books/A27_{bid}.txt'
 if not source.exists():
  import urllib.request,unicodedata
  raw=urllib.request.urlopen(f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt',timeout=30).read().decode('utf-8-sig')
  txt=re.split(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK[^\n]*\n',raw,maxsplit=1,flags=re.I)[-1]
  txt=re.split(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK',txt,maxsplit=1,flags=re.I)[0]
  txt=''.join(c for c in unicodedata.normalize('NFKD',txt.lower())if not unicodedata.combining(c));txt=re.sub('[^a-z]+',' ',txt).strip();txt=re.sub(r'(.)\1+',r'\1',txt)
  (G/f'books/A27_{bid}.txt').write_text(txt)
 else:shutil.copy2(source,G/f'books/A27_{bid}.txt')
summaries=[];certs=[]
for fi,frame in enumerate(FRAMES):
 clock('stage2_frame_before',frame=frame);h,mode=parameters(frame);ctx=source_context(0 if mode else h);nctx=null_context(h)
 entries,_=menus(27,h);parents=[];nulls=[];answers=[];packetmeta=[]
 for i in range(4):
  src=ctx['packet']('A27',56600+i%2,1046200000+100*fi+i)
  assert ctx['provenance'](src)==sum(L if mode else[n-h for n in L])
  rng=random.Random(1046201000+100*fi+i);w=[rng.randrange(27),rng.randrange(27),0,0];q=list(range(83));rng.shuffle(q)
  tail=physical('M61_A4',83,27,w,q,text=src['plaintext'])[1]
  if mode:ct=tail;lead=src['plaintext'][0][:h];truecr=[t[h:n]for t,n in zip(src['plaintext'],SHAPE)]
  else:
   available=sorted(set(range(83))-{c[0]for c in tail});leader=rng.sample(available,h);ct=[leader+c for c in tail];lead=[];truecr=[t[:n-h]for t,n in zip(src['plaintext'],SHAPE)]
  assert list(map(len,ct))==L and set(sum(ct,[]))==set(range(83))and all(x!=y for row in ct for x,y in zip(row,row[1:]))
  assert physical('M61_A4',83,27,w,q,ct=ct if mode else[c[h:]for c in ct])[0]==src['plaintext']
  suffix=[c[h:]for c in ct];hits=nctx['independent_blocks'](suffix)
  lib=nctx['library']();hs=(nctx['Hit']*4096)();nh=lib.discover881(nctx['arr'](sum(suffix,[])),hs,4096);assert 0<=nh<4096
  native=[{k:getattr(hs[j],k)for k in ['i','j','s','t','u','v','d','n','rich','literal']}for j in range(nh)];assert native==hits
  wrong=random.Random(1046202000+100*fi+i).sample([e for e in entries if cribs(e,27)!=truecr],50)
  menu=[dict(cr=cribs(e,27),origin=e['original_indices'])for e in wrong]+[dict(cr=truecr,origin='TRUTH')]
  random.Random(1046204000+100*fi+i).shuffle(menu);trueindex=next(j for j,e in enumerate(menu)if e['origin']=='TRUTH')
  ans=G/f'answers/pilot_{frame}_{i}.json';write(ans,dict(w=w,q=q,leading=lead,true_index=trueindex,text=src['plaintext'],source=src));answers.append(ans)
  inp=G/f'inputs/pilot_{frame}_{i}.json';write(inp,dict(ciphertext=ct,menu=menu));parents.extend(packet(ct,e['cr'],frame)for e in menu)
  for k in range(4):
   child,cert=make_null(ct,h,1046210000+400*fi+4*i+k,hits);cert.update(frame=frame,parent=i,null=k);certs.append(cert)
   nulls.extend(packet(child,e['cr'],frame)for e in menu)
  packetmeta.append(dict(parent=i,source=pin(ans),input=pin(inp),native_independent_detector_match=True,physical_roundtrip=True))
 nout,ncall=batch('pilot_nulls_'+frame,nulls)
 write(R/f'PILOT_NULL_SEAL_{frame}1046.json',dict(status='SEALED_BEFORE_PARENT_COUNTS',output=ncall['output'],null_packets=16,menu_calls=len(nout)))
 pout,pcall=batch('pilot_parents_'+frame,parents)
 write(R/f'PILOT_OUTPUT_SEAL_{frame}1046.json',dict(status='SEALED_BEFORE_ANSWER_GRADING',parent_output=pcall['output'],null_output=ncall['output'],answers=[pin(p)for p in answers]))
 kept=0;kills=[];grades=[]
 for i,answer in enumerate(answers):
  ans=read(answer);trueid=reduced_id(ans['w'],ans['leading'],27);own=pout[i*51+ans['true_index']];ok=trueid in own['survivor_ids'];kept+=ok
  wronglive=sum(bool(pout[i*51+j]['survivor_ids'])for j in range(51)if j!=ans['true_index']);kills.append((50-wronglive)/50)
  grades.append(dict(parent=i,true_id=trueid,true_kept=ok,wrong_survivors=wronglive,wrong_entries=50))
 ns=sum(any(nout[i*51+j]['survivor_ids']for j in range(51))for i in range(16));passed=kept>=3 and(statistics.median(kills)>=.8 or ns<=4)
 row=dict(frame=frame,status='PASS'if passed else'LOW_POWER',truth_kept=kept,parents=4,median_wrong_kill=statistics.median(kills),null_surviving_packets=ns,null_packets=16,grades=grades,calls=[ncall,pcall],parents_metadata=packetmeta)
 summaries.append(row);write(R/'PILOT1046.json',dict(status='IN_PROGRESS',frames=summaries));clock('stage2_frame_complete',frame=frame,status=row['status'],truth=kept,nulls=ns,median_wrong_kill=row['median_wrong_kill'])
write(R/'PILOT1046.json',dict(status='COMPLETE',frames=summaries,powered=[r['frame']for r in summaries if r['status']=='PASS'],owner_gate_credit=0,books=[pin(G/f'books/A27_{b}.txt')for b in [56600,56601]]))
write(G/'PILOT_NULL_CERTIFICATES1046.json',certs)
write(R/'PILOT_CERTIFICATES1046.json',dict(status='PASS',nulls=len(certs),certified=sum(c['label']=='NULL_CERTIFIED'for c in certs),minimum_changes=min(c['changed_positions']for c in certs),certificates=pin(G/'PILOT_NULL_CERTIFICATES1046.json')))
clock('stage2_complete',powered=[r['frame']for r in summaries if r['status']=='PASS'])
checkpoint('stage2 four-parent null-first power pilots')
