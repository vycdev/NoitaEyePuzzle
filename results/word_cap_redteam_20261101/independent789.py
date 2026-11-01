print('789_SCRIPT_ENTRY', flush=True)
import faulthandler
faulthandler.enable()
import os, sys, json, hashlib, time, math, re, itertools, collections, datetime
from pathlib import Path
D=Path(__file__).resolve().parent
ROOT=D.parents[1]
G=D/'generated'
for k in ('TMPDIR','TMP','TEMP'): os.environ[k]=str(G/'tmp')
os.environ['XDG_CACHE_HOME']=str(G/'cache')
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'): os.environ[k]='1'
IDS=[1400,1342,5186,11940,13691,13920,36190,7000,45046]
OLD=ROOT/'results/word_alphabet_20261031'
START=datetime.datetime(2026,11,1,2,10,22,tzinfo=datetime.timezone.utc)
def sha(b): return hashlib.sha256(b).hexdigest()
def canonical(x): return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
def save(name,x): (D/name).write_text(json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2)+'\n')
def load(name): return json.loads((D/name).read_text())
def checkpoint(stage):
    now=datetime.datetime.now(datetime.timezone.utc)
    elapsed=(now-START).total_seconds()
    assert elapsed<10800, 'hard awake deadline'
    with (D/'CHECKPOINTS.jsonl').open('a') as f: f.write(json.dumps(dict(stage=stage,utc=now.isoformat(),elapsed_seconds=elapsed,own_cpu_seconds=time.process_time()))+'\n')
    print(stage,now.isoformat(),round(elapsed,3),flush=True)
def tokens(text):
    m=list(re.finditer(r'\S+',text))
    return [x.group().casefold() for x in m],[(x.start(),x.end()) for x in m]
def sliding(a,width):
    if len(a)<width:return []
    c=collections.Counter(a[:width]);out=[len(c)]
    for i in range(width,len(a)):
        old=a[i-width];c[old]-=1
        if c[old]==0:del c[old]
        c[a[i]]+=1;out.append(len(c))
    return out
def direct(a,w): return [len(set(a[i:i+w])) for i in range(max(0,len(a)-w+1))]
def stats(a,w=1027):
    v=sliding(a,w)
    return dict(windows=len(v),minimum=min(v) if v else None,first_minimum=v.index(min(v)) if v else None,
      counts={str(k):sum(x<=k for x in v) for k in (41,82,83)},first={str(k):next((i for i,x in enumerate(v) if x<=k),None) for k in (41,82,83)})
def require_unfiltered(original,stream,positions):
    assert positions==list(range(len(original))) and stream==original,'filtered or position-changing stream'
def ic(a):
    c=collections.Counter(a);n=len(a)
    return sum(v*(v-1) for v in c.values())/(n*(n-1)) if n>=2 else None
def controls():
    checkpoint('stage1_controls_start')
    inject=[];tuples=0
    for n in range(2,7):
      for a in range(1,n+2):
        counts=[]
        for previous in range(n):
          count=0
          for x in itertools.permutations(range(n),a):
            tuples+=1
            count+=previous not in x
          assert count==(math.perm(n-1,a) if a<=n-1 else 0)
          counts.append(count)
        inject.append(dict(N=n,A=a,admissible_per_previous=counts))
    assert tuples<100000
    banks=[]
    for n in range(2,8):
      for a in range(n+1):
        got=sum(not(set(r)&{(x+1)%n for x in r}) for r in itertools.combinations(range(n),a))
        expected=n*math.comb(n-a,a)//(n-a) if 2*a<=n else 0
        assert got==expected;banks.append(dict(N=n,A=a,count=got))
    arrays=0;comparisons=0
    for size in range(9):
      for arr in itertools.product(range(3),repeat=size):
        arrays+=1
        for w in range(1,10):
          assert sliding(arr,w)==direct(arr,w);comparisons+=1
    fixtures=[]
    for types in (41,82,83):
      a=[i%types for i in range(1027)]
      assert stats(a)['minimum']==types and stats(a)['windows']==1
      fixtures.append(dict(types=types,result=stats(a)))
    # Same full histogram: 83 types each repeated26 times. Clustered halves
    # have <=41 types in some windows, interleaving has83 in every window.
    clustered=[v for v in range(83) for _ in range(26)]
    interleaved=list(range(83))*26
    assert collections.Counter(clustered)==collections.Counter(interleaved)
    assert stats(clustered)['counts']['41']>0 and stats(interleaved)['counts']['82']==0
    assert sliding([0]*1027+[1],1027)==[1,2]
    assert stats([])['minimum'] is None and stats([0]*1026)['windows']==0
    assert ic([]) is None and ic([0]) is None and ic([0,1])==0
    for k in (41,82,83):
      a=list(range(k))+[0]*(1027-k)+[k]
      assert sliding(a,1027)==direct(a,1027)==[k,k+1]
    text='ÄITI  äiti\nÖY äyri ÅBO åbo'
    ts,sp=tokens(text)
    assert ts==['äiti','äiti','öy','äyri','åbo','åbo']
    assert all(text[a:b].casefold()==t for t,(a,b) in zip(ts,sp))
    rejected=False
    try:require_unfiltered([0,1,2,0],[0,0],[0,3])
    except AssertionError:rejected=True
    assert rejected
    save('CONTROLS.json',dict(status='PASS',injection_tuples=tuples,injections=inject,banks=banks,arrays=arrays,scanner_comparisons=comparisons,fixtures=fixtures,concentration=dict(clustered=stats(clustered),interleaved=stats(interleaved)),unicode_tokens=ts,unicode_spans=sp,filtered_as_unfiltered_rejected=rejected))
    checkpoint('stage1_controls_complete')
def theorem():
    assert load('CONTROLS.json')['status']=='PASS'
    checkpoint('stage2_theorem_start')
    closed=[];alternatives=[]
    for n in range(2,7):
      tested=legal=0
      for u in itertools.permutations(range(n)):
        inv=[u.index(i) for i in range(n)]
        for h in range(n):
          rset=set(range(n))-{h}
          for r in rset:
            lhs=r not in {u[x] for x in rset};rhs=u[h]==r
            assert lhs==rhs;tested+=1;legal+=lhs
            # Pulling emitted card at r places it at h.
            if lhs: assert inv[r]==h
      assert tested<25000
      closed.append(dict(N=n,triples=tested,legal=legal))
      count=0
      for s in itertools.permutations(range(n)):
        for h in range(n):
          for r in range(n):
            if r==h:continue
            q=s.index(r);t=list(range(n));t[h],t[q]=t[q],t[h]
            assert s[t[h]]==r
            assert (q==h)==all(t[x]==x for x in range(n))
            count+=1
      alternatives.append(dict(N=n,CIH789_legal_actions=count))
    resets=0;replays=0
    for n in range(2,7):
      h=n-1;read=list(range(n-1))
      for deck in itertools.permutations(range(n)):
        assert deck[h] not in [deck[r] for r in read];resets+=1
        for c in itertools.product(range(n),repeat=3):
          if c[0]==deck[h] or c[0]==c[1] or c[1]==c[2]:continue
          d=list(deck)
          for x in c:
            r=next(r for r in read if d[r]==x)
            d[h],d[r]=d[r],d[h]
            assert d[h]==x
          replays+=1
    save('THEOREM.json',dict(status='PASS',closed=closed,CIH789=alternatives,reset_decks=resets,continuation_replays=replays,reset_counterexample=dict(N=3,deck=[0,1,2],readers=[0,1],ciphertext=[2],admitted=False),universal_cap=82,independent_bank_cap=41,literal_H82='NOT_BUILT',new_law='CIH789 theoretical only'))
    checkpoint('stage2_theorem_complete')
def book_export():
    p=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/word_alphabet_20261031/generated/books.jsonl')
    manifest=json.loads((OLD/'GENERATED_MANIFEST.json').read_text())
    entry=next(x for x in manifest['files'] if x['path']=='generated/books.jsonl')
    raw=p.read_bytes()
    assert len(raw)==entry['bytes'] and sha(raw)==entry['sha256']
    b=json.loads(raw)
    assert [x['book'] for x in b['books']]==IDS
    return p,raw,b
def inspect():
    checkpoint('public_input_pin_check')
    p,raw,b=book_export()
    print(json.dumps(dict(path=str(p),bytes=len(raw),sha256=sha(raw),keys=list(b),books=[{k:(len(v) if k=='text' else v) for k,v in x.items()} for x in b['books']]),ensure_ascii=False),flush=True)
    save('INPUT_EXPORT.json',dict(path=str(p),bytes=len(raw),sha256=sha(raw),book_ids=IDS))
def provenance(text,a,sp,start):
    assert 0<=start<=len(a)-1027
    end=start+1027;lo=sp[start][0];hi=sp[end-1][1]
    window=a[start:end];c=collections.Counter(window)
    r=collections.Counter(tuple(window[i:i+24]) for i in range(1004))
    return dict(token_start=start,token_end_exclusive=end,character_start=lo,character_end_exclusive=hi,
      source_span_sha256=sha(text[lo:hi].encode()),token_sequence_sha256=sha(canonical(window)),
      distinct=len(c),IC=ic(window),vocabulary_counts=dict(sorted(c.items())),
      repeated24_distinct=sum(v>=2 for v in r.values()),repeated24_occurrences=sum(v for v in r.values() if v>=2),
      excerpt=' '.join(window[:16]))
def tables(summaries):
    return dict(descriptive=True,window_tokens=1027,rows=[{k:s[k] for k in ('book','language','tokens','windows','minimum','first_minimum','counts','first','unfiltered_IC','normalized_text_sha256')} for s in summaries],
      total_windows=sum(s['windows'] for s in summaries),qualifying_windows=sum(s['counts']['82'] for s in summaries))
def census():
    assert load('CONTROLS.json')['status']=='PASS' and load('THEOREM.json')['status']=='PASS'
    checkpoint('stage3_census_start')
    p,raw,b=book_export()
    oldrows=json.loads((OLD/'VOCABULARIES.json').read_text())['rows']
    entropy=json.loads((OLD/'ENTROPY_UNICITY.json').read_text())['rows']
    diagnostic=[];summaries=[];hrows=[]
    pins={}
    for rel in ['notes/WORD_ALPHABET_20261031.md','notes/WORD_UNITS_AND_CODE_HISTORY_20261024.md','results/lazy_deck_search_20261031/BANK_PROOF.md']+['results/word_alphabet_20261031/'+x for x in ('ARITHMETIC.json','ONE_HOLE_RESET_QUALIFICATION.json','ENTROPY_UNICITY.json','UNICITY_ACTUAL_MACHINES.json','VOCABULARIES.json','FINAL_LABEL.json','REPRODUCE.md','GENERATED_MANIFEST.json','PINS.json','theory786.py','vocab_check786.py','source786.cjs')]+['results/key_selected_return_20261031/boot754.py','results/solver_portfolio_eye_20261031/watch765.cpp']:
      data=(ROOT/rel).read_bytes();pins[rel]=dict(bytes=len(data),sha256=sha(data))
    save('HISTORICAL_PINS.json',pins)
    for book in b['books']:
      checkpoint('book_'+str(book['book'])+'_start')
      text=book['text'];a,sp=tokens(text)
      assert set(text)<=set(book['alphabet']) and all(x not in text for x in '\t\n\r')
      assert a==text.casefold().split(' ') and all(a)
      require_unfiltered(a,a,list(range(len(a))))
      freq=collections.Counter(a);first={}
      for i,x in enumerate(a):first.setdefault(x,i)
      order=sorted(freq,key=lambda x:(-freq[x],first[x]))
      for v in (41,82,83):
        vocab=order[:v];vset=set(vocab);kept=[x for x in a if x in vset]
        old=next(x for x in oldrows if x['book']==book['book'] and x['V']==v)
        exported=next(x for x in b['word_books'][str(v)] if x['book']==book['book'])
        lookup={x:i for i,x in enumerate(vocab)}
        units=[lookup[x] for x in kept]
        assert vocab==old['vocabulary']==exported['vocab']
        assert len(a)==old['total_tokens']==exported['total_words']
        assert len(kept)==old['retained']==exported['retained']
        assert units==[ord(x)-256 for x in exported['text']]
        value=ic(kept);assert abs(value-old['IC'])<1e-14
        h0=-math.fsum((c/len(kept))*math.log2(c/len(kept)) for c in collections.Counter(kept).values())
        bg=collections.Counter(zip(kept,kept[1:]));outgoing=collections.Counter(kept[:-1])
        h1=-math.fsum((c/(len(kept)-1))*math.log2(c/outgoing[x]) for (x,y),c in bg.items())
        ent=next(x for x in entropy if x['book']==book['book'] and x['V']==v)
        assert abs(h0-ent['H0'])<1e-10 and abs(h1-ent['H1_conditional'])<1e-10
        diagnostic.append(dict(book=book['book'],language=book['language'],V=v,retained=len(kept),total_tokens=len(a),IC=value,coverage=len(kept)/len(a),vocabulary_exact=True,exported_unit_stream_exact=True,H0=h0,H1=h1))
        if v==41:hrows.append(dict(book=book['book'],H0=h0,H1=h1))
      counts=sliding(a,1027);s=stats(a)
      assert s['windows']==max(0,len(a)-1026)==len(counts)
      starts=sorted({x for x in [s['first_minimum'],*s['first'].values()] if x is not None})
      selected=[provenance(text,a,sp,x) for x in starts]
      s.update(book=book['book'],language=book['language'],tokens=len(a),global_types=len(freq),
        normalized_text_characters=len(text),normalized_text_utf8_bytes=len(text.encode()),normalized_text_sha256=sha(text.encode()),
        original_source_metadata={k:book[k] for k in ('path','bytes','sha256')},unfiltered_IC=ic(a),selected=selected)
      save('BOOK_'+str(book['book'])+'.json',s);summaries.append(s)
      (G/('window_counts_'+str(book['book'])+'.json')).write_bytes(canonical(counts))
      # Full normalized text is deliberately ignored, and is unchanged.
      (G/('normalized_'+str(book['book'])+'.txt')).write_text(text)
      print('CENSUS',book['book'],s['windows'],s['minimum'],s['counts'],flush=True)
      checkpoint('book_'+str(book['book'])+'_complete')
    save('FILTERED_REPLICATION.json',dict(status='PASS',rows=diagnostic,role='frequency-filtered diagnostic, not a natural restricted source'))
    save('ENTROPY_REPLICATION.json',dict(rows=hrows))
    save('CENSUS.json',tables(summaries))
    checkpoint('stage3_census_complete')
def matching(n,k):return math.factorial(n)//(math.factorial(n-2*k)*2**k*math.factorial(k))
def arithmetic():
    checkpoint('stage2_arithmetic_review_start')
    deck=math.log2(math.factorial(83))
    rail=math.log2(matching(41,3)*matching(42,3))
    values=dict(deck=deck,R41=deck+41*rail,I41=deck+41*rail+math.log2(83*41),
       K41_supplied_frame=deck+41*8*math.log2(math.comb(83,2)),
       K41_free_common_upper=2*deck+math.log2(math.factorial(83)//math.factorial(42))+41*8*math.log2(math.comb(83,2)),
       R8_at82_ILLEGAL=deck+82*math.log2(matching(41,4)*matching(42,4)),
       I41_arbitrary_reader_order=deck+41*rail+math.log2(83)+math.log2(math.factorial(41)))
    old=json.loads((OLD/'ARITHMETIC.json').read_text())['bits']
    for ours,theirs in [('R41','R41'),('K41_supplied_frame','K41_fixed_frame_proxy'),('K41_free_common_upper','K0_common_key_upper_bound'),('R8_at82_ILLEGAL','R8_at82_ILLEGAL'),('I41_arbitrary_reader_order','I41_with_bank_and_reader_order')]:
      assert abs(values[ours]-old[theirs])<1e-9
    ent=json.loads((OLD/'ENTROPY_UNICITY.json').read_text())['rows']
    actual=json.loads((OLD/'UNICITY_ACTUAL_MACHINES.json').read_text())['rows']
    rows=[]
    names={'I41_cyclic_bank':'I41','K41_supplied_frame_proxy':'K41_supplied_frame','K41_common_fields_upper':'K41_free_common_upper'}
    for row in actual:
      bit=values[names[row['model']]]
      assert abs(bit-row['bits'])<1e-9
      original=next(x for x in ent if x['V']==41 and x['book']==row['book'])
      assert row['H0']==original['H0'] and row['H1']==original['H1_conditional']
      units={h:bit/(math.log2(41)-row[h]) for h in ('H0','H1')}
      assert all(abs(units[h]-row['unicity_'+h])<1e-7 for h in units)
      rows.append(dict(book=row['book'],model=row['model'],bits=bit,**units))
    ranges={m:{h:[min(r[h] for r in rows if r['model']==m),max(r[h] for r in rows if r['model']==m)] for h in ('H0','H1')} for m in names}
    save('ARITHMETIC_REVIEW.json',dict(status='PASS',bits=values,unicity_ranges=ranges,rows=rows,
      quoted_min_H1=min(r['H1'] for r in rows),quoted_max_H1=max(r['H1'] for r in rows),
      qualifications=['Descriptions may be redundant and are not seed-support entropy or recoverable key bits.',
      'ARITHMETIC and ENTROPY_UNICITY retain the arbitrary41! reader-order description; UNICITY_ACTUAL_MACHINES and final report use only41 cyclic starting readers.',
      'H1 is in-sample empirical conditional entropy on a frequency-filtered stream, optimistic for prediction; H0 discards order.',
      'Description/redundancy is a heuristic unicity scale, not a proof of nonrecovery or of unique plaintext.']))
    checkpoint('stage2_arithmetic_review_complete')
def independent_counts(a,w):
    # Each occurrence is counted only in windows where it is the first of
    # its type. Range-add those window starts; no sliding frequency table.
    total=max(0,len(a)-w+1);difference=[0]*(total+1);last={}
    for j,x in enumerate(a):
      previous=last.get(x,-1);last[x]=j
      lo=max(0,j-w+1,previous+1);hi=min(j,total-1)
      if lo<=hi:difference[lo]+=1;difference[hi+1]-=1
    running=0;out=[]
    for v in difference[:total]:running+=v;out.append(running)
    return out
def validate():
    checkpoint('stage4_validation_start')
    p,raw,b=book_export();rows=[];checked=0;allwindows=0
    # Independent last-occurrence algorithm is also checked on every tiny
    # array before use on books.
    tiny=0
    for n in range(9):
      for a in itertools.product(range(3),repeat=n):
        for w in range(1,10):
          assert independent_counts(a,w)==direct(a,w);tiny+=1
    for book in b['books']:
      s=load('BOOK_'+str(book['book'])+'.json');text=book['text']
      # Separate literal-space tokenizer/offset construction; original text
      # has already been checked to contain only single interword spaces.
      original=text.split(' ');a=[x.casefold() for x in original]
      sp=[];pos=0
      for x in original:sp.append((pos,pos+len(x)));pos+=len(x)+1
      total=len(a)-1026
      assert total==s['windows'] and total>0 and sp[0][0]==0 and sp[-1][1]==len(text)
      saved=json.loads((G/('window_counts_'+str(book['book'])+'.json')).read_text())
      assert len(saved)==total and len(a[0:1027])==len(a[total-1:total-1+1027])==1027
      independent=independent_counts(a,1027)
      assert independent==saved
      assert min(independent)==s['minimum'] and independent.index(min(independent))==s['first_minimum']
      for k in (41,82,83):
        assert sum(x<=k for x in independent)==s['counts'][str(k)]
        assert next((i for i,x in enumerate(independent) if x<=k),None)==s['first'][str(k)]
      starts={i*(total-1)//31 for i in range(32)}|{x['token_start'] for x in s['selected']}
      assert len({i*(total-1)//31 for i in range(32)})==32
      assert 0 in starts and total-1 in starts
      audits=[]
      for i in sorted(starts):
        window=a[i:i+1027];counter={x:window.count(x) for x in set(window)}
        assert len(counter)==saved[i]
        lo=sp[i][0];hi=sp[i+1026][1];span=text[lo:hi]
        assert span.casefold().split(' ')==window
        # Separate direct repeat comparison rather than production Counter.
        tuples=[tuple(window[j:j+24]) for j in range(1004)]
        rc={x:tuples.count(x) for x in set(tuples)} if any(x['token_start']==i for x in s['selected']) else None
        selected=next((x for x in s['selected'] if x['token_start']==i),None)
        if selected:
          assert selected['vocabulary_counts']==dict(sorted(counter.items()))
          assert selected['source_span_sha256']==sha(span.encode())
          assert selected['token_sequence_sha256']==sha(canonical(window))
          assert selected['character_start']==lo and selected['character_end_exclusive']==hi
          assert selected['IC']==sum(v*(v-1) for v in counter.values())/(1027*1026)
          assert selected['repeated24_distinct']==sum(v>=2 for v in rc.values())
          assert selected['repeated24_occurrences']==sum(v for v in rc.values() if v>=2)
        audits.append(dict(start=i,distinct=len(counter),source_span_sha256=sha(span.encode())))
      rows.append(dict(book=book['book'],direct_windows=len(starts),windows_full_independent=total,audits=audits))
      checked+=len(starts);allwindows+=total
    rebuild=G/'empty_rebuild';rebuild.mkdir(exist_ok=False)
    summaries=[load('BOOK_'+str(i)+'.json') for i in IDS]
    rebuilt=tables(summaries);(rebuild/'CENSUS.json').write_bytes(canonical(rebuilt))
    assert canonical(rebuilt)==canonical(load('CENSUS.json'))
    for rel,pin in load('HISTORICAL_PINS.json').items():
      data=(ROOT/rel).read_bytes();assert len(data)==pin['bytes'] and sha(data)==pin['sha256']
    assert sha(raw)==load('INPUT_EXPORT.json')['sha256']
    assert all(sha(x['text'].encode())==s['normalized_text_sha256'] for x,s in zip(b['books'],summaries))
    save('VALIDATION.json',dict(status='PASS',tiny_last_occurrence_checks=tiny,direct_windows=checked,full_independent_windows=allwindows,rows=rows,canonical_table_rebuild_equal=True,input_hashes_unchanged=True))
    checkpoint('stage4_validation_complete')
def reconcile():
    checkpoint('reconciliation_start')
    controls=load('CONTROLS.json');theory=load('THEOREM.json')
    old=json.loads((OLD/'ARITHMETIC.json').read_text())
    compared=0
    for row in old['smallN']:
      n=row['N'];a=row['A']
      bank=next(x for x in controls['banks'] if x['N']==n and x['A']==a)
      assert row['independent_banks']==bank['count'];compared+=1
      if n<=6:
        injection=next(x for x in controls['injections'] if x['N']==n and x['A']==a)
        # Producer counts completed permutations, not just emission injections.
        expected=injection['admissible_per_previous'][0]*math.factorial(n-a)
        assert row['actions_per_target']==[expected]*a
    for row in old['closed_bank']:
      ours=next(x for x in theory['closed'] if x['N']==row['N'])
      assert ours['triples']==row['N']*row['checks'] and ours['legal']==row['N']*row['legal']
    save('RECONCILIATION.json',dict(status='PASS',bank_rows_compared=compared,
      final_step786_cap_disagreements=0,filtered_retention_IC_disagreements=0,empirical_entropy_disagreements=0,
      findings=[
       dict(item='A<=82 and independent-bank41',disposition='CONFIRMED with universal support, reachable post-emission states, deterministic single emission, and per-state injectivity;41 is frame-specific.'),
       dict(item='BANK_PROOF historical reset omission',disposition='Historical unqualified every-sequence wording is false at the first output; N3 counterexample agrees with786 ONE_HOLE_RESET_QUALIFICATION. Final786 report is already qualified. Highlight for lead review; no new final786 cap error.'),
       dict(item='Literal H82',disposition='NOT_BUILT confirmed: U=S o T and U(h)=r imply T(h)=S^-1(r); reader r=S(h) forces forbidden self-pair(h,h). CIH789 is a new zero-or-one-swap theoretical law, not an8-swap sampler or a historical experiment repair.'),
       dict(item='I41 descriptions',disposition='Historical ARITHMETIC/ENTROPY use2726.501528 bits for83 banks times41! reader orders. Actual cyclic-bank sampler description uses83 times41=3403 choices,2567.342489 bits. Final786 actual-machine table and report are correct.'),
       dict(item='K41 descriptions',disposition='4262.189292 bits assumes common frame supplied; unknown common readers/S add657.889692 description bits to loose4920.078984. Ordered possibly-overlapping pair tapes are redundant, not eight-disjoint-swap counts.'),
       dict(item='Published enumeration versus independent enumeration',disposition='Producer completes action permutations while independent checker counts emission injections. Multiply injections by(N-A)! to compare. Closed-bank independent oracle ranges allN holes while producer fixes one; divide byN. Counts agree.'),
       dict(item='Natural-source escape',disposition='New exhaustive unfiltered census was not performed in786. Its frequency-filtered proxy cannot supply a natural restricted-vocabulary premise. No qualifying window among these nine books; no broader source/cipher exclusion.'),
       dict(item='Published unicity range',disposition='1444.735431--6546.360788 units reproduced from actual-machine description/H1 redundancy. Finite-book empirical assumptions and nonidentifiability prevent treating it as a recovery impossibility proof.')]))
    save('FINAL_LABEL.json',dict(label='CAP_SCOPE_CORRECTED',cap_verdict='CAP_CONFIRMED',source='SOURCE_NOT_FOUND_IN_PINS',
      reason='First-applicable scope-error label applies to historical BANK_PROOF first-output omission, already corrected by786. No new error in final qualified786 claim; all controls and census validation pass.',
      historical_fault_for_lead_review='BANK_PROOF lacks reset admission qualification, already corrected in786; old I41 intermediate description includes arbitrary reader order.',
      missing_books=[],startup_stalls=0,readable_unknown_eye_text=False,family_points=0,key_bits_removed=0,recovery_gate_credit=0,WORD_NONE_regraded=False,qualifying_windows=load('CENSUS.json')['qualifying_windows']))
    checkpoint('reconciliation_complete')
def deliver():
    checkpoint('delivery_start')
    c=load('CENSUS.json');v=load('VALIDATION.json');control=load('CONTROLS.json');t=load('THEOREM.json');ar=load('ARITHMETIC_REVIEW.json')
    assert v['status']=='PASS'
    books=[load('BOOK_'+str(i)+'.json') for i in IDS]
    filtered=load('FILTERED_REPLICATION.json')['rows']
    initial=Path(__file__).read_text().split('def book_export():',1)[0]+"if __name__=='__main__':\n    {'controls':controls,'theorem':theorem}[sys.argv[1]]()\n"
    assert sha(initial.encode())==load('INDEPENDENT_FREEZE.json')['files']['independent789.py_initial']
    (D/'INDEPENDENT_CORE.py').write_text(initial)
    kalevala_ic=[next(r['IC'] for r in filtered if r['book']==i and r['V']==83) for i in (5186,7000)]
    census_table='\n'.join(f"|{s['book']}|{s['language']}|{s['tokens']:,}|{s['windows']:,}|{s['minimum']}|{s['first_minimum']}|0 / 0 / 0|" for s in books)
    filtered_table='\n'.join('|'+str(i)+'|'+ ' / '.join(str(next(r['retained'] for r in filtered if r['book']==i and r['V']==n)) for n in (41,82,83))+'|'+ ' / '.join(f"{next(r['IC'] for r in filtered if r['book']==i and r['V']==n):.9f}" for n in (41,82,83))+'|' for i in IDS)
    minima_table='\n'.join(f"|{s['book']}|{s['selected'][0]['token_start']}|{s['selected'][0]['character_start']}–{s['selected'][0]['character_end_exclusive']}|{s['selected'][0]['IC']:.9f}|{s['selected'][0]['repeated24_distinct']} / {s['selected'][0]['repeated24_occurrences']}|" for s in books)
    title='# Word-alphabet cap and unfiltered public-text red-team — step789\n\n'
    body=f'''No readable unknown Eye text appeared or was sought. The universal 82-unit cap is confirmed; none of **{c['total_windows']:,}** unfiltered 1,027-token windows in the nine pinned books has at most82 types. Source label: **SOURCE_NOT_FOUND_IN_PINS**. Under the requested first-applicable rule the administrative label is **CAP_SCOPE_CORRECTED**, solely for the old BANK_PROOF first-output omission, already corrected in step786. There is no new mathematical error in step786's final qualified cap. WORD_NONE is unchanged; zero family points, zero removed key bits and zero recovery-gate credit.

Start **2026-11-01 02:10:22 UTC**; hard awake deadline05:10:22, numerical cutoff04:45:22 with25 minutes reserved for delivery. All numerical stages finished by02:16:02 UTC, far inside their20/35/50/30-minute caps. CHECKPOINTS.jsonl records UTC, elapsed awake time (this Mac does not sleep), and own CPU before/after stages and books. WATCH.jsonl records successful collection of every child, zero caps and zero STARTUP_STALL events. There are no missing books or external blockers. The initial native compile did not explicitly override TMPDIR; compiler-internal transient placement on that first build is unverified. The identical watcher was rebuilt with task-local TMPDIR/module cache before delivery. All explicit output paths are task-owned.

The independent proof and checking routines were sealed in INDEPENDENT_FREEZE.json before producer theory/vocabulary/production code inspection. Published results were already exposed: this is independent implementation, not blinded research. The first controls and theorem each passed on their first execution. Reconciliation was repeated only to make the administrative label obey the first-applicable historical-scope rule; no numerical result or selection changed. The producer code was read, never imported or executed. This task did not read lane1 step788 notes/results, wait for another lane, inspect other processes, or collect an old helper.

The proof, quantifiers and reset qualification
-------------------------------------------

For nonempty reachable states and a fixed set W of A units legal at every reachable state, let emission e(q,w) be deterministic and injective in w and let transition t(q,w) be deterministic. Assume every finite admitted input has no adjacent equal outputs. Choose an emitted label c and the following reachable state q'. Every w in W must then satisfy e(q',w)≠c. The injection W→C\\{{c}} proves **A≤N−1**, hence82 atN83. Reachable post-emission states suffice; a reset-only bank or a finite observed sample alone does not establish the universal premise. PROOF.md gives the full argument.

The bound is sharp: in state p, map N−1 unit indices bijectively onto sorted C\\{{p}} and transition to the emitted label. Without injectivity, arbitrarily many units may all emit(p+1)modN. Without universal support, N nominal words can emit their own labels while grammar forbids only the last output; conditional support isN−1 although the nominal union isN. Thus global vocabulary and conditional next-unit support are different quantities. A larger alphabet, side information, or multiple outputs per word also changes the premises.

For the specific independent-bank frames R∩S(R)=∅, bijective S gives2A≤N, soA≤41. On anN-cycle, the exact number of sizeA independent banks is N/(N−A)·binomial(N−A,A), zero when2A>N; atN83/A41 this is83. This41-cap is not a theorem about every no-double machine, nor an automatic cap on the historical keyed common-shuffle K0.

For a closed bank F=R∪{{h}}, pull action d'(x)=d(U_r(x)) is universally legal iff U_r(h)=r. The emitted card d(r) moves to the hole, and every other bank card becomes readable. Every no-double **continuation over F** is therefore decoded, conditional on an admitted first output. At reset the hole card d(h) is unreadable. N3/reset deck[0,1,2], readers[0,1], ciphertext[2] is a one-symbol counterexample to the unqualified statement in historical BANK_PROOF.md. It agrees exactly with step786's ONE_HOLE_RESET_QUALIFICATION.json and final note. Highlight this old wording for lead review under its original scope; no historical bytes were edited. Flat first-label admission is82/83, costing only−log2(82/83)=0.017487427 bits for that reference distribution; continuation legality costs zero once admitted, without implying language/source likelihood.

H82 remains unbuilt
------------------

Writing U=S∘T, closed-hole legality requires T(h)=S⁻¹(r). The frozen moving-hole cycle has reader r=S(h), hence T(h)=h. Its mandated transposition on(h,S⁻¹(r)) is(h,h), which is not a transposition; adding other disjoint swaps cannot fix that contradiction. No identity was silently substituted and no H82 cohort was run. **CIH789** is a newly named theoretical zero-or-one-swap alternative: T=id in that exceptional case, otherwise T=(h,S⁻¹(r)). All{sum(x['CIH789_legal_actions'] for x in t['CIH789']):,} N2–6 actions satisfy U(h)=r. This certifies small-N legality only; it is neither the historical eight-swap sampler nor an identifiability result, and is not presented as a repair of the historical experiment.

Description and entropy arithmetic
---------------------------------

Let M(n,k)=n! / ((n−2k)!·2^k·k!). The independent integer-factorial calculation reproduces:

|Object|Bits|Meaning|
|---|---:|---|
|83! label deck|413.899300670|Abstract labelled deck|
|R41|2555.609897194|log2(83!)+41log2(M(41,3)M(42,3))|
|I41 cyclic bank|2567.342488630|R41+log2(83·41)|
|K41 supplied frame|4262.189291667|log2(83!)+41·8log2(binomial(83,2))|
|K41 unknown common fields upper|4920.078983756|Adds log2(83P41)+log2(83!) for readers and shuffle|
|Arbitrary reader-order I41 description|2726.501528455|Uses83·41! choices; not actual cyclic-bank order|
|R8 atA82|5887.628711598|Arithmetic only; independent rail bank is illegal|

The common-field addition is657.889692089 bits. K41's ordered possibly-overlapping pair tape is a redundant description, not eight disjoint swaps. The old ARITHMETIC.json and ENTROPY_UNICITY.json retain the larger arbitrary-reader-order I41 description; UNICITY_ACTUAL_MACHINES.json and final step786 note correctly use2567.342489. Abstract description counts, common fields, implemented finite seed support and recoverable key entropy are different objects. This task does not measure seed support; an s-bit seed sampler can reach at most2^s keys regardless of a larger nominal description space. No key bits are removed.

The unicity arithmetic divides the chosen description by log2(41)−H. H0 is empirical whole-stream token entropy; H1 is empirical conditional entropy from adjacent retained tokens, normalized by the number of adjacent pairs. These are frequency-filtered streams. H0 ignores order and in-sample finite-book H1 can overstate predictability. All27 H0/H1 pairs independently match the producer within1e−10; all27 actual-machine unicity rows match. The quoted cross-model H1 range is **1444.735431–6546.360788 units**, rounding to1445–6546. By model, I41 spans1444.735431–3415.951299, supplied-frame K41 spans2398.486338–5671.012385, and loose common-fields K41 spans2768.704395–6546.360788. These heuristic scales neither prove that plaintext cannot be recovered nor prove uniqueness or supply a solver. No iid legality bit count is treated as independent evidence under a shared unknown key.

Pinned public text and exact census
----------------------------------

Input is the exact manifest-declared public export `/Users/vycdev/code/NoitaEyePuzzle-lane3/results/word_alphabet_20261031/generated/books.jsonl`:8,551,044 bytes, SHA256 `cb419cdf12d4d6508ec76def5f1083be8c815359911cf3258322bbc3f47d2ad3`. That container includes the original normalized text and filtered diagnostic views, all public. No alternative cache, raw-source path or new download was needed. The words are **already normalized**, uppercase alphabetic text with single spaces. We retain every original normalized token, Unicode-casefold it and keep original Unicode-codepoint offsets. Native punctuation fidelity is not claimed. Metadata's original-source hashes are identified as inherited metadata; actual normalized UTF8 hashes are independently recorded in every BOOK file. Input hashes remain unchanged.

All original contiguous1,027-token windows were enumerated without frequency filtering, dropped tokens, replacements or imposed repeats. The first minimum and first threshold hits were frozen selections. No threshold hit exists. Starts below are zero-based; first/last windows are included.

|Book|Language|Tokens|Windows|Minimum types|First minimum start|Counts≤41 /≤82 /≤83|
|---|---|---:|---:|---:|---:|---|
{census_table}

All three thresholds have zero counts in every book, and their first-hit positions are null (NA), not invented zero positions. A total of{c['total_windows']:,} windows is a factual census; it is **descriptive**, with no p-value or statistical clustering claim. These minima are not evidence that the eyes use words. SOURCE_NOT_FOUND_IN_PINS says nothing beyond these nine normalized books; it excludes no cipher family and does not regrade WORD_NONE.

Every deterministic minimum has exact book/text hashes, normalized token and character intervals, full vocabulary counts and source-span SHA256 in `BOOK_<id>.json`. Each has at most16 excerpt tokens; full normalized texts and all per-window counts remain ignored. Minimum-window diagnostics, without extra text selection:

|Book|Token start|Original character interval [start,end)|Unfiltered token IC|Repeated24 distinct / occurrences|
|---|---:|---|---:|---|
{minima_table}

Repeated24 uses all1,004 starts in each1,027-token minimum window, permits overlap, and counts occurrences only for strings occurring at least twice. Whole-book unfiltered IC is separately in CENSUS.json. Ordinary readable public excerpts are not unknown Eye plaintext or ALERTs. There is no qualifying source to offer with≤82 types, and no automatic cipher reopening.

Filtered diagnostic reproduction (not the source premise)
--------------------------------------------------------

Whole-book frequency ranking with first-occurrence ties reproduces all27 vocabularies, every retained unit of the exported filtered streams, retained counts and IC. This deliberately filtered table is separate from the unfiltered census:

|Book|Retained41 /82 /83|IC41 /82 /83|
|---|---|---|
{filtered_table}

English/Finnish Kalevala top83 IC is {kalevala_ic[0]:.12f} / {kalevala_ic[1]:.12f} (full precision in FILTERED_REPLICATION.json), agreeing with step786's rounded0.063291/0.020175. Thus the older0.0645/0.0279 quote is not reproduced under these pins. Filtering away other words provides no evidence of naturally restricted vocabulary.

Independent controls, validation and preservation
-------------------------------------------------

CONTROLS.json records{control['injection_tuples']:,} emission-injection tuples N2–6 (including impossibleA=N+1), all cyclic-bank subsets N2–7,9,841 exhaustive arrays and88,569 direct-set scanner comparisons. First/last windows, exactly1,027 tokens, shorter/empty inputs,41/82/83 transitions, Unicode Finnish casefold/provenance, zero/NA IC and deliberately filtered-as-unfiltered rejection all pass. Both1,027-token82/83-type plants are detected exactly. Equal-global-histogram clustered/interleaved sequences produce different restricted-window counts exactly, so the local-concentration effect has measured detection power without a rare-rate gate.

Theorem checks cover{sum(x['triples'] for x in t['closed']):,} all-hole closed-bank triples,872 reset decks and98,378 admitted length-three continuations N2–6. Compared with786, action-permutation counts equal injection counts times(N−A)!, and all-hole counts equal fixed-hole counts timesN; there is no disagreement. Removing injectivity or universal support has explicit constructive counterexamples in PROOF.md.

VALIDATION.json records a separately implemented last-occurrence/range-add counter checked against direct sets on88,569 tiny cases, then against **every{c['total_windows']:,} window**. Direct sets independently recount all nine extrema and32 evenly spaced windows/book: **{v['direct_windows']}** distinct windows. Token boundaries, source spans, word counts, IC and repeated24 diagnostics match. Aggregate tables rebuilt from saved per-book summaries in empty task storage have canonical JSON equality. The export, each normalized book and every allowlisted historical input are unchanged. RECONCILIATION.json explains all object/premise differences and highlights the historical reset omission; no other discrepancy remains.

There was no raw Eye read/hash/reconstruction, private fixture access, unknown-key search, new cipher cohort, recovery-gate run, game/save/login, external post/contact, package installation, settings/power/event-log change or intervention in unrelated processes. One serial computational child was owned and collected at a time; library threads were one. Python used the unchanged754 boot with−I−S−B and marker/faulthandler first; the task-owned native watcher uses765's Mach-timebase conversion for its own child's CPU and wait4 for collection. Shared ledgers/map/README/AGENTS and all other task paths were left unchanged. This extends786's proposed corpus check, and differs from the20261024 word-unit mask/source-history task; the relevant committed ledger/map entries were read before any novelty statement. No novelty for the already-published cap/reset/H82 conclusions is claimed.

Three unbuilt follow-ups, ranked by cheapness times plausibility
---------------------------------------------------------------

1. **New controlled-vocabulary public sources**: freeze a small pinned corpus of primers, litanies and deliberately restricted prose, then scan original1,027-token windows with this exact validated census. Cheapness high, plausibility moderate. No source has been collected or scanned here.
2. **Explicit context-grammar support cost**: define a fixed83-nominal-unit grammar admitting at most82 next units, then measure source acceptance/rejection and conditional entropy on held-out public spans before any encryption. Cheapness moderate, plausibility moderate; the nominal/conditional counterexample here is only a proof, not this source experiment.
3. **CIH789 source identifiability**: enumerate finite toy keys and source-supported plaintext equivalence classes under the newly specified conditional-identity law before designing any word-cipher cohort. Cheapness moderate to low, plausibility uncertain. This task proves local legality only and performs none of that enumeration.

Exact reproduction is in results/word_cap_redteam_20261101/REPRODUCE.md. GENERATED_MANIFEST.json records SHA256/size for ignored task bulk and completed logs; compact receipts and source scripts are committed. The staged artifact-budget receipt is CHECK_ARTIFACT_BUDGET.json. Lane1 receives only notes/pending/step789_IDEAS_ROWS.md; it owns the shared ledger and map.
'''
    (ROOT/'notes/WORD_CAP_REDTEAM_20261101.md').write_text(title+body)
    pending=f'''# Step789 lane2 handoff

The82-word cap holds under universal support and injective single-output decoding, with reset admission required for one-hole continuation universality; the literal H82 self-pair remains illegal. All{c['total_windows']:,} unfiltered windows in nine pinned books exceed82 types, so this census supplies no restricted-vocabulary source and changes no family points, key bits, recovery credit or WORD_NONE verdict.

|Tier|Hypothesis|Expected observation|Test|Result / numerical line|
|---|---|---|---|---|
|1|Universal no-double machine hasA≤N−1; independent cyclic banks satisfy2A≤N.|No admissible injection atA≥N; independent bank maxfloor(N/2).|Independent N2–6 injection enumeration; N2–7 all bank subsets; exact combinatorial proof.|CAP_CONFIRMED mathematical verdict;{control['injection_tuples']:,} injections;41 cyclic banks cap and83 banks atN83/A41.|
|1|Closed one-hole continuation claim needs admitted first output; literal H82 requires an illegal self-pair.|Reset-hole first label fails; r=S(h) forcesT(h)=h.|All-hole finite oracle,872 reset decks,98,378 continuation replays; exact equations.|Administrative CAP_SCOPE_CORRECTED for old BANK_PROOF wording already corrected in786; H82 NOT_BUILT, no cipher run.|
|1|Pinned original natural text supplies≤82-type1,027-token windows.|At least one unfiltered qualifying window with exact provenance.|Every window across nine pinned books; separate last-occurrence recount and297 direct windows.|SOURCE_NOT_FOUND_IN_PINS:0/{c['total_windows']:,} at≤41/82/83. Minima1400:325,1342:352,5186:295,11940:528,13691:569,13920:533,36190:545,7000:551,45046:491.|
|1|Final actual-machine description/unicity arithmetic is reproducible.|I41≈2567, K41 supplied≈4262, loose≈4920; H1 range≈1445–6546.|Integer-factorial counts;27 exact filtered count/IC/entropy comparisons and27 actual unicity rows.|PASS:2567.342489/4262.189292/4920.078984 bits;1444.735431–6546.360788 units. Old intermediate I41 includes41! reader order; no nonrecovery proof.|

All controls/validation passed; input hashes unchanged; missing books0; STARTUP_STALL0; unknown readable Eye text0. Report: [WORD_CAP_REDTEAM_20261101.md](../WORD_CAP_REDTEAM_20261101.md); receipts: [FINAL_LABEL.json](../../results/word_cap_redteam_20261101/FINAL_LABEL.json).

NEXT: Freeze a small pinned public corpus of controlled-vocabulary primers and litanies, then apply the unchanged unfiltered1,027-token window census without Eye fitting or encryption.
'''
    (ROOT/'notes/pending/step789_IDEAS_ROWS.md').write_text(pending)
    checkpoint('delivery_report_complete')
def budget():
    import runpy,io,contextlib
    for i,(key,value) in enumerate([('pack.threads','1'),('index.threads','1'),('maintenance.auto','false'),('gc.auto','0')]):
      os.environ['GIT_CONFIG_KEY_'+str(i)]=key;os.environ['GIT_CONFIG_VALUE_'+str(i)]=value
    os.environ['GIT_CONFIG_COUNT']='4'
    capture=io.StringIO();ec=0
    try:
      with contextlib.redirect_stdout(capture):runpy.run_path(str(ROOT/'scripts/check_artifact_budget.py'),run_name='__main__')
    except SystemExit as e:ec=e.code
    output=capture.getvalue();print(output,flush=True)
    save('CHECK_ARTIFACT_BUDGET.json',dict(exit=ec,output=output))
    assert ec==0
def manifest():
    checkpoint('manifest_and_closeout')
    entries=[]
    for p in sorted(G.rglob('*')):
      if not p.is_file() or 'tmp' in p.relative_to(G).parts or 'cache' in p.relative_to(G).parts or p.name.startswith('manifest_'):continue
      data=p.read_bytes();entries.append(dict(path=str(p.relative_to(D)),bytes=len(data),sha256=sha(data)))
    save('GENERATED_MANIFEST.json',dict(files=entries,excludes=['transient tmp/cache','current manifest launch log'],total_bytes=sum(x['bytes'] for x in entries)))
    receipts=[json.loads(x) for x in (D/'WATCH.jsonl').read_text().splitlines()]
    assert all(x['collected'] and not x['startup_stall'] and not x['capped'] and x['exit']==0 for x in receipts)
    save('DELIVERY.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),elapsed_awake_seconds=(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds(),completed_children_before_current=len(receipts),all_collected=True,startup_stalls=0,missing_books=[],numerical_stages_complete=True))
if __name__=='__main__':
    {'controls':controls,'theorem':theorem,'inspect':inspect,'census':census,'arithmetic':arithmetic,'validate':validate,'reconcile':reconcile,'deliver':deliver,'budget':budget,'manifest':manifest}[sys.argv[1]]()
