"""Task622 reducers written independently. No601 producer counters imported."""
import collections,itertools,subprocess,pathlib,json,math,re
import oracle622 as O
P=pathlib.Path(__file__).resolve().parent;G=P/'generated'
PAIRS=list(itertools.combinations(range(9),2));FLOORS=dict(passages=18,extras=13,closures=69,noncommuting=119,triangle_agreements=25)
EXEMPT={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def at(pt,v):return pt[v//1000][v%1000]
def constraints(ref,entries,truncated=False):
 eq=[];neq=[]
 for i,j,a,b,same in [(0,1,0,24,1),(0,1,24,28,0),(0,1,28,32,1),(0,1,32,36,0),(0,1,36,49,1),(6,8,0,20,1),(6,8,20,22,0),(6,8,22,53,1)]:
  for k in range(a,b):(eq if same else neq).append((1000*i+k,1000*j+k))
 kin_count=len(eq)
 for i,j in PAIRS:
  d=next((k for k,(a,b) in enumerate(zip(ref[i],ref[j])) if a!=b),min(len(ref[i]),len(ref[j])))
  if d<25:neq.append((1000*i+d,1000*j+d))
 for e in entries:
  for k in range(e['length']):
   a,b=e['start']+k,e['other_start']+k
   if truncated and (protected(e['i'],a) or protected(e['j'],b)):continue
   eq.append((1000*e['i']+a,1000*e['j']+b))
 fixed={1000*i+k:ref[i][k] for i in range(len(ref)) for k in range(25)}
 return eq,neq,fixed,kin_count
def protected(i,k):return k<25 or i in (0,1) and 24<=k<49 or i in (6,8) and 20<=k<53

def source(q):
 pt=q['pt'];ref=q['kin_reference'];entries=q['placement'];tr=q['arm'].startswith('T-');eq,neq,fixed,kinc=constraints(ref,entries,tr)
 assert all(at(pt,a)==at(pt,b) for a,b in eq);assert all(at(pt,a)!=at(pt,b) for a,b in neq);assert all(at(pt,v)==x for v,x in fixed.items())
 vertices=[1000*i+k for i,p in enumerate(pt) for k in range(len(p))];groups,ix=O.components(eq,vertices)
 omitted=[]
 for e in entries:
  om=[k for k in range(e['length']) if tr and (protected(e['i'],e['start']+k) or protected(e['j'],e['other_start']+k))];omitted.append(om);assert len(om)==e['clipped_links'] and e['retained_links']==e['length']-len(om)
 b=O.book(q['book']['id']);text=b['text'];alphabet=b['alphabet'];offers=[]
 if tr:
  assert len(entries)==len(q['fragments'])==18;assigned={}
  for n,(e,s) in enumerate(zip(entries,q['fragments'])):
   assert 0<=s<=len(text)-e['length'];offers.append(dict(entry=n,at=s,length=e['length'],targets=[(e['i'],e['start']),(e['j'],e['other_start'])]))
   for k in range(e['length']):
    a,z=e['start']+k,e['other_start']+k
    if protected(e['i'],a) or protected(e['j'],z):continue
    for v in [1000*e['i']+a,1000*e['j']+z]:
     if ix[v] not in assigned:assigned[ix[v]]=alphabet.index(text[s+k])
  for v in vertices:assert at(pt,v)==assigned.get(ix[v],at(ref,v)),'truncated first-visit donor/untouched provenance'
 else:
  offers=[dict(entry=f['entry'],at=f['at'],length=f['length'],targets=[(entries[f['entry']]['i'],entries[f['entry']]['start']),(entries[f['entry']]['j'],entries[f['entry']]['other_start'])]) for f in q['donors'] if f['kind']=='passage']
  assert len(offers)==18
  # Reconstruct the first-visit offers from a different literal BFS component numbering.
  candidates={};order=[];extras=iter(q['donors'][18:]);intra=[]
  def visit(v,value,s,offset,kind,entry):
   c=ix[v]
   if c not in candidates:candidates[c]=dict(value=value,at=s,offset=offset,kind=kind,entry=entry);order.append(c)
  for f,e in zip(q['donors'][:18],entries):
   assert f['kind']=='passage' and f['length']==e['length'];s=f['at'];tokens=[alphabet.index(c) for c in text[s:s+f['length']]];assert f['tokens']==tokens
   if '-W-' in q['arm']:assert (s==0 or text[s-1]==' ') and (s+f['length']==len(text) or text[s+f['length']]==' ') and text[s]!=' ' and text[s+f['length']-1]!=' '
   local={}
   for k,value in enumerate(tokens):
    for i,pos in [(e['i'],e['start']+k),(e['j'],e['other_start']+k)]:
     c=ix[1000*i+pos]
     if c in local and local[c]['value']!=value:intra.append(dict(entry=f['entry'],body=i,position=pos,offset=k,component=c,first=local[c],offered=value))
     if c not in local:local[c]=dict(value=value,offset=k)
     visit(1000*i+pos,value,s,k,'passage',f['entry'])
  for edges,kind in [(eq[:kinc],'kin'),(neq,'inequality')]:
   for edge in edges:
    for v in edge:
     if ix[v] not in candidates:
      f=next(extras);assert f['kind']==kind and f['length']==1 and f['tokens']==[alphabet.index(text[f['at']])];visit(v,f['tokens'][0],f['at'],0,kind,None)
  assert next(extras,None) is None
  actual=[x|{'component':ix[x['component']]} for x in q['intra_span_conflicts']];assert intra==actual,'intra-span conflict export'
  values={ix[v]:val for v,val in fixed.items()};neighbors=collections.defaultdict(set)
  for a,z in neq:neighbors[ix[a]].add(ix[z]);neighbors[ix[z]].add(ix[a])
  assignments=iter(q['assignment']);rejections=iter(q['donor_rejections'])
  for c in order:
   if c in values:continue
   a=next(assignments);assert ix[a['component']]==c;f=candidates[c]
   for j in range(a['rejected']):
    reject=next(rejections);assert ix[reject['component']]==c
    assert {k:reject[k] for k in f}==f if j==0 else reject['kind']=='retry' and reject['offset']==0
    assert alphabet.index(text[reject['at']+reject['offset']])==reject['value'];assert reject['value'] in [values[z] for z in neighbors[c] if z in values]
   if a['rejected']:assert a['kind']=='retry' and a['offset']==0
   else:assert all(a[k]==v for k,v in f.items())
   assert alphabet.index(text[a['at']+a['offset']])==a['value'];assert a['value'] not in [values[z] for z in neighbors[c] if z in values];values[c]=a['value']
  assert next(assignments,None) is None and next(rejections,None) is None
  for c,g in enumerate(groups):
   for v in g:assert at(pt,v)==values.get(c,at(ref,v))
  overwrites=[]
  for f in offers:
   for k,c in enumerate(text[f['at']:f['at']+f['length']]):
    for i,pos in f['targets']:
     value=alphabet.index(c);final=pt[i][pos+k]
     if value!=final:overwrites.append(dict(entry=f['entry'],body=i,position=pos+k,offset=k,component=ix[1000*i+pos+k],offered=value,final=final))
  assert overwrites==[x|{'component':ix[x['component']]} for x in q['overwritten_coordinates']]
 sizes=sorted(map(len,groups),reverse=True);unique=len(set(tuple(sorted(e)) for e in eq));overwritten=sum(pt[i][pos+k]!=alphabet.index(c) for f in offers for k,c in enumerate(text[f['at']:f['at']+f['length']]) for i,pos in f['targets'])
 assert q['planning']['attempts']==len(q['planning']['rejected'])+1
 # Literal contradiction witness consumption for every rejected S layout.
 for rejected in q['planning']['rejected']:check_certificate(ref,rejected)
 return dict(status='PASS',links_required=sum(e['length'] for e in entries),links_retained=len(eq)-kinc,links_omitted=sum(map(len,omitted)),omitted_offsets=omitted,largest_component=max(sizes),component_histogram=dict(collections.Counter(sizes)),implied_extra_equalities=sum(s*(s-1)//2 for s in sizes)-unique,changed_positions=sum(x!=y for a,b in zip(pt,ref) for x,y in zip(a,b)),proposal_overwrites=overwritten,proposal_coordinates=sum(2*f['length'] for f in offers),intra_span_conflicts=len(q.get('intra_span_conflicts',[])),donor_retries=len(q.get('donor_rejections',[])),layout_rejections=len(q['planning']['rejected']),layout_attempts=q['planning']['attempts']),offers

def check_certificate(ref,rejected):
 eq,neq,fixed,_=constraints(ref,rejected['entries']);c=rejected['certificate']
 def path(steps,start,end):
  now=start
  for step in steps:
   assert step['from']==now;assert {step['from'],step['to']}==set(eq[step['equality_index']]);now=step['to']
  assert now==end
 if c['type']=='fixed_conflict':
  a,b=c['left'],c['right'];assert fixed[a['at']]==a['value']!=b['value']==fixed[b['at']];path(c['path'],a['at'],b['at'])
 elif c['type']=='inequality_conflict':
  a,b=neq[c['inequality_index']];path(c['path'],a,b)
 elif c['type']=='fixed_inequality_conflict':
  a,b=neq[c['inequality_index']];x,y=c['left'],c['right'];assert fixed[x['at']]==x['value']==y['value']==fixed[y['at']];path(c['left_path'],a,x['at']);path(c['right_path'],b,y['at'])
 else:raise AssertionError(c['type'])

def physics(q):
 key=q['key'];N=len(key['deck']);A=len(key['read']);spare=next(x for x in range(N) if x not in key['read'])
 # Rebuild supplied action permutations from physical transposition tapes and shuffle.
 for letter,tape in enumerate(key['tapes']):
  positions=list(range(N))
  for x,y in tape:positions[x],positions[y]=positions[y],positions[x]
  assert [key['S'][x] for x in positions]==key['actions'][letter]
 for plain,cipher in zip(q['pt'],q['S']):
  assert len(plain)==len(cipher) and all(a!=b for a,b in zip(cipher,cipher[1:]))
  for decode in (False,True):
   deck=key['deck'][:];recent=[];last=-1;out=[]
   for value in cipher if decode else plain:
    phase=sum(recent);bank=[deck[key['read'][a if key['id']=='K0' else (phase-a)%A]] for a in range(A)]
    if last in bank:bank[bank.index(last)]=deck[spare]
    assert len(set(bank))==A and last not in bank
    letter=bank.index(value) if decode else value;last=bank[letter];out.append(letter if decode else last)
    positions=list(range(N))
    for x,y in key['tapes'][letter]:positions[x],positions[y]=positions[y],positions[x]
    deck=[deck[key['S'][x]] for x in positions]
    if key['H']:recent=(recent+[letter])[-key['H']:]
   assert out==(plain if decode else cipher)
 return sum(map(len,q['pt']))

def lag(bodies):
 rows=[];hits=[0]*64;exposures=[0]*64;longest=0
 for i,j in itertools.combinations(range(len(bodies)),2):
  a,b=bodies[i],bodies[j];n=min(len(a),len(b));d=next((k for k in range(n) if a[k]!=b[k]),n);h=[];ex=[];run=0
  for k in range(1,65):
   valid=0<d<n and d+k<n;match=valid and a[d+k]==b[d+k];ex.append(int(valid));h.append(int(match));hits[k-1]+=match;exposures[k-1]+=valid;run=run+1 if match else 0;longest=max(longest,run)
  rows.append(dict(i=i,j=j,lcp=d,hits=sum(h[:32]),opportunities=sum(ex[:32])))
 s=sum(hits[:32]);sel=[next((r for r in rows if (r['i'],r['j'])==p),dict(hits=0,opportunities=0)) for p in [(0,1),(6,8)]];dh=sum(r['hits'] for r in sel);de=sum(r['opportunities'] for r in sel);bins=[(0,4),(4,8),(8,16),(16,32),(32,64)]
 return dict(S2=s,E8=O.ratio(sum(hits[:8]),s),background=O.ratio(s-dh,sum(exposures[:32])-de),designated_share=O.ratio(dh,s),role_E1W1_share=O.ratio(sel[0]['hits'],s),role_E4E5_share=O.ratio(sel[1]['hits'],s),Lmax=longest,lag_counts=hits,opportunities=exposures,pairs=rows,occupancy_counts=[sum(hits[a:b]) for a,b in bins],occupancy_denominators=[sum(exposures[a:b]) for a,b in bins],occupancy_rates=[O.ratio(sum(hits[a:b]),sum(exposures[a:b])) for a,b in bins])

def graph(q,slow=False,nodecap=20000000):
 if slow is True:
  h=q['H'];data=f"{len(q['S'])} {len(h)}\n"+''.join(str(len(v))+' '+' '.join(map(str,v))+'\n' for v in q['S'])
  for e in h:data+=' '.join(str(e[k]) for k in ['i','j','start','end','other_start','other_end','offset','length'])+' '+str(len(e['arrows']))+' '+' '.join(str(v) for pair in e['arrows'] for v in pair)+'\n'
  got=subprocess.run([str(G/'oracle_graph622'),str(nodecap)],input=data,text=True,capture_output=True,check=True).stdout.split()
  return dict(zip(['passages','extras','max_offsets','closures','noncommuting','triangle_agreements','triangle_failures'],map(int,got[:7])))|{'closure_status':got[8]}
 h=q['H'];s=q['S'];edges=[];adj=collections.defaultdict(list);maps=[];offsets=collections.defaultdict(set)
 for n,x in enumerate(h):
  f=dict(x['arrows']);maps.append(f);offsets[x['i'],x['j']].add(x['offset'])
  for a,b,left,right,shift,m,label in [(x['i'],x['j'],x['start'],x['end'],x['offset'],f,2*n),(x['j'],x['i'],x['other_start'],x['other_end'],-x['offset'],{v:k for k,v in f.items()},2*n+1)]:
   e=dict(a=a,b=b,left=left,right=right,shift=shift,map=m,label=label);edges.append(e);adj[a].append(e)
 extra=[(x['i'],x['j'],x['start'],x['other_start'],x['length']) not in EXEMPT for x in h];nc=0
 for i in range(len(h)):
  for j in range(i):
   if not(extra[i] or extra[j]):continue
   f,g=maps[i],maps[j]
   for v in set(f)&set(g):
    if g[v] in f and f[v] in g:nc+=f[g[v]]!=g[f[v]]
 best=bad=0;closing=collections.defaultdict(list)
 for e in edges:closing[e['a'],e['b'],e['shift']].append(e)
 for e in edges:
  for f in adj[e['b']]:
   if f['b']==e['a']:continue
   left2=max(e['left'],f['left']-e['shift']);right2=min(e['right'],f['right']-e['shift'])
   if left2>=right2:continue
   for g in closing[f['b'],e['a'],-e['shift']-f['shift']]:
    left=max(left2,g['left']-e['shift']-f['shift']);right=min(right2,g['right']-e['shift']-f['shift'])
    if left>=right:continue
    labels=set(s[e['a']][left:right]);wrong=sum(g['map'][f['map'][e['map'][x]]]!=x for x in labels);bad+=wrong
    if not wrong:best=max(best,len(labels))
 if slow:
  count=nodes=0;capped=False
  def extend(root,body,seen,shift,left,right,first,last,depth):
   nonlocal count,nodes,capped
   nodes+=1
   if nodes>nodecap:capped=True;return
   for e in adj[body]:
    if e['label']==(last^1):continue
    l=max(left,e['left']-shift);r=min(right,e['right']-shift)
    if l>=r:continue
    if e['b']==root:
     if depth+1<=8 and shift+e['shift']==0 and first<(e['label']^1):count+=1
    elif depth+1<8 and e['b']>root and e['b'] not in seen:extend(root,e['b'],seen|{e['b']},shift+e['shift'],l,r,first,e['label'],depth+1)
    if capped or count>=70:return
  for root in range(len(s)):
   for e in adj[root]:
    if e['b']>root:extend(root,e['b'],{root,e['b']},e['shift'],e['left'],e['right'],e['label'],e['label'],1)
    if capped or count>=70:break
   if capped or count>=70:break
  status='UNKNOWN' if capped else 'AT_LEAST' if count>=70 else 'EXACT'
 else:
  data=f'{len(s)} {len(h)}\n'+''.join(' '.join(str(x[k]) for k in ['i','j','start','end','other_start','other_end','offset'])+'\n' for x in h)
  result=subprocess.run([str(G/'closures622'),str(nodecap)],input=data,text=True,capture_output=True,check=True).stdout.split();count,nodes,status=int(result[0]),int(result[1]),result[2]
 return dict(passages=len(h),extras=sum(extra),max_offsets=max(map(len,offsets.values()),default=0),closures=count,closure_status=status,noncommuting=nc,triangle_agreements=best,triangle_failures=bad)

def conjunction(values):return False if False in values else None if None in values else True

def corners(r):
 g=r['graph'];f={k:None if k=='closures' and g['closure_status']=='UNKNOWN' and g[k]<v else g[k]>=v and (k!='triangle_agreements' or g['triangle_failures']==0) for k,v in FLOORS.items()};f['max_offsets']=g['max_offsets']>=4
 criteria=dict(S2=45<=r['S2']<=95,designated_share=r['designated_share'] is not None and r['designated_share']>=.25,background=r['background'] is not None and r['background']<=.05,E8=r['E8'] is not None and r['E8']<=.30,occ_1_4=r['occupancy_rates'][0] is not None and r['occupancy_rates'][0]<=6/144,occ_5_8=r['occupancy_rates'][1] is not None and r['occupancy_rates'][1]>=8/144)
 five=conjunction([f[k] for k in FLOORS]);six=conjunction(list(f.values()));ret=all(criteria.values())
 return dict(floor_hits=f,five_floor_joint=five,six_floor_joint=six,return_criteria=criteria,return_corner=ret,corner_five=conjunction([five,ret]),corner_six=conjunction([six,ret]))

def language_fast(texts,b,offers):
 counts=collections.Counter();v=b['vocab'];bg=b['bigrams'];book=b['text']
 for text in texts:
  complete=[]
  for m in re.finditer('[^ ]+',text):
   full=m.start()>0 and m.end()<len(text);kind='complete' if full else 'edge';counts['vocab_'+kind+'_d']+=1;counts['vocab_'+kind+'_n']+=m.group() in v
   if full:complete.append(m.group())
  for x,y in zip(complete,complete[1:]):counts['vocab_pair_d']+=1;counts['vocab_pair_n']+=(x,y) in bg
 per=[]
 for f in offers:
  start=f['at'];end=start+f['length'];words=[]
  for m in re.finditer('[^ ]+',book[start:end]):
   a,z=start+m.start(),start+m.end()
   if (a==0 or book[a-1]==' ') and (z==len(book) or book[z]==' '):words.append((a-start,z-start,m.group()))
  for body,pos in f['targets']:
   text=texts[body];retained=0
   for a,z,w in words:
    equal=text[pos+a:pos+z]==w;counts['donor_word_n']+=equal;counts['donor_word_d']+=1;retained+=equal
    counts['donor_bounded_word_n']+=equal and (pos+a==0 or text[pos+a-1]==' ') and (pos+z==len(text) or text[pos+z]==' ')
   for (a,z,w),(aa,zz,ww) in zip(words,words[1:]):counts['donor_pair_d']+=1;counts['donor_pair_n']+=text[pos+a:pos+zz]==book[start+a:start+zz]
   per.append(dict(entry=f['entry'],body=body,offered_words=len(words),retained_words=retained))
 out={k:int(counts[k]) for k in ['vocab_complete_n','vocab_complete_d','vocab_edge_n','vocab_edge_d','vocab_pair_n','vocab_pair_d','donor_word_n','donor_word_d','donor_bounded_word_n','donor_pair_n','donor_pair_d']}
 for name in ['vocab_complete','vocab_edge','vocab_pair','donor_word','donor_pair']:out[name+'_fraction']=O.ratio(out[name+'_n'],out[name+'_d'])
 out['donor_bounded_word_fraction']=O.ratio(out['donor_bounded_word_n'],out['donor_word_d']);out['offer_target_counts']=per;return out

def reduce(q,slow=False):
 assert q['status']=='ok';cost,offers=source(q);characters=physics(q);b=O.book(q['book']['id']);texts=[''.join(b['alphabet'][x] for x in p) for p in q['pt']];lm=language_fast(texts,b,offers);assert lm==O.language(texts,b,offers),'language independent recount';r=lag(q['S']);assert (r['lag_counts'],r['opportunities'])==O.lag_oracle(q['S']);assert sum(r['opportunities'][:32])==1152
 r.update({k:q[k] for k in ['trial','cohort','family','arm','language','source_hash','key_hash']},book=q['book']['id'],graph=graph(q),source_audit=cost,language_metrics=lm,physical_characters_each_direction=characters,source_attempts=q['source_attempts'],source_rejections=q['source_rejections'],kin_rejections=sum(x['rejections'] for x in q['kin_edits']))
 if slow:assert r['graph']==graph(q,slow=True),'slow graph'
 r.update(corners(r));return r
