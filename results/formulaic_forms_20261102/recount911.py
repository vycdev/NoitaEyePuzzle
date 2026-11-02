"""Independent algorithms; rebuild all summaries from saved rows."""
from study911 import *
from recount907 import independent_map,independent_late
from catalog911 import extract

def independent_longest(pt):
 best=0
 for i,a in enumerate(pt):
  for b in pt[i+1:]:
   prev=[0]*(len(b)+1)
   for s,x in enumerate(a):
    cur=[0]*(len(b)+1)
    for t,y in enumerate(b):
     if x==y:
      cur[t+1]=prev[t]+1
      if s!=t:best=max(best,cur[t+1])
    prev=cur
 return best
def pattern(a):
 ids={};out=[]
 for x in a:
  if x not in ids:ids[x]=len(ids)
  out.append(ids[x])
 return tuple(out)
def independent_cipher_map(ct):
 cuts=[0]*9
 for j in range(9):cuts[j]=max((lcp(ct[i],ct[j])for i in range(j)),default=0)
 patterns=[]
 for j,b in enumerate(ct):
  ix=collections.defaultdict(list)
  for t in range(cuts[j],len(b)-23):ix[pattern(b[t:t+24])].append(t)
  patterns.append(ix)
 hits=[]
 for i,a in enumerate(ct):
  for j in range(i+1,9):
   b=ct[j]
   for sig,ss in patterns[i].items():
    for s in ss:
     for t in patterns[j].get(sig,[]):
      d=t-s;begin=max(cuts[i],cuts[j]-d);end=min(len(a),len(b)-d);f={};inv={};q=s;literal=0
      while q<end:
       x,y=a[q],b[q+d]
       if x in f and f[x]!=y or y in inv and inv[y]!=x:break
       f[x]=y;inv[y]=x;literal+=x==y;q+=1
      n=q-s
      if n<24 or n-len(f)<3 or 4*literal>n:continue
      if s>begin:
       x,y=a[s-1],b[t-1]
       if (x not in f or f[x]==y)and(y not in inv or inv[y]==x):continue
      hits.append((i,j,s,q,t,t+n,d,n,n-len(f),literal))
 off=[sum(L[:i])for i in range(9)];parent=list(range(1027));spans=collections.defaultdict(list)
 def root(x):
  while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
  return x
 for i,j,s,e,t,v,d,n,rich,lit in hits:
  spans[i,j,d].append((s,e))
  for k in range(n):
   a,b=root(off[i]+s+k),root(off[j]+t+k)
   if a!=b:parent[b]=a
 M=0
 for v in spans.values():
  endpoint=-1
  for s,e in sorted(v):
   M+=s>=endpoint;endpoint=max(endpoint,e)
 groups=collections.defaultdict(list)
 for b in range(9):
  for k in range(L[b]):groups[root(off[b]+k)].append(b)
 groups=[v for v in groups.values()if len(v)>1];R=sum(map(len,groups));J=len(groups);largest=max(map(len,groups),default=0);unused=9-len({x for v in groups for x in v});conf=all(set(v)<={0,1,2}or set(v)<={4,6,7,8}for v in groups)
 return dict(MAPW=M>=12 and largest<=5 and unused>=2 and conf and 327<=R<=399 and 100<=J<=122,M=M,R=R,J=J,largest=largest,unused=unused,confined=conf,hits=len(hits)),sorted(hits)

def recount():
 clock('STAGE6_RECOUNT_BEFORE');t=time.monotonic();errors=[];docs=documents();byid={d['id']:d for d in docs};books=json.loads((P/'BOOKS.json').read_text());reconstructed=[]
 for q in books['sources']:reconstructed.extend(extract(q))
 if reconstructed!=docs:errors.append('PUBLIC_SOURCE_RECORD_REBUILD')
 screen=json.loads((P/'SCREEN.json').read_text());rebuilt={};receipt={};checked=0
 for cell,old in screen['cells'].items():
  genre,lang=cell.split('|');path=G/'screen'/f'{genre}_{lang}.jsonl';saved=[json.loads(x)for x in path.open()];rr=[];count=0;repeatcounts=0;previous={}
  for p in saved:
   s,r=p['source'],p['row'];rr.append(r);expected=make_set(byid[s['book']],s['start'])
   if canonical(expected)!=canonical(s):errors.append((cell,r['set_id'],'SOURCE'))
   if s['book']in previous and s['start']<=previous[s['book']]:errors.append((cell,r['set_id'],'SET_OVERLAP'))
   previous[s['book']]=max(s['end_records'])
   select=r['set_id']<16 or r['MAPW']or r['FF_MR']
   if not select:continue
   count+=1;got=independent_map(s['pt'])
   for k,v in got.items():
    if r[k]!=v:errors.append((cell,r['set_id'],k,r[k],v))
   longest=independent_longest(s['pt'])
   if r['longest']!=longest:errors.append((cell,r['set_id'],'LONGEST'))
   # Independent24-mer maximal-run enumeration (frozen907 recount) already
   # supplies M; exact lengths are also replayed from frozen window output.
   hist=dict(collections.Counter(str(w[4])for w in windows(s['pt'])))
   if hist!=r['repeat_lengths']:errors.append((cell,r['set_id'],'LENGTH_HISTOGRAM'))
   repeatcounts+=sum(hist.values())
  available=pool(docs,genre,lang,'cal');new=screen_summary(rr,genre,lang,len(available));rebuilt[cell]=new
  if json.loads(canonical(new))!=old:errors.append((cell,'SCREEN_TABLE_REBUILD'))
  receipt[cell]=dict(sets=count,all_MAPW_passes=sum(r['MAPW']for r in rr),all_FF_MR_passes=sum(r['FF_MR']for r in rr),shifted_runs_recounted=repeatcounts,source_sets_reconstructed=len(saved));checked+=count
  clock('RECOUNT_SCREEN_CHECKPOINT',cell=cell,sets=count)
 # Recount every control MAPW/LATE5 pass and every transport-discordant row,
 # plus16 fixed controls. Cipher-map independence uses partition signatures,
 # rather than native discover's start-by-start bijection loop.
 controls=[];native_checks=0;selected=0;inverse=0;ct_ind=0;cipher_witnesses=[]
 for line in(G/'control/packets.jsonl').open():
  p=json.loads(line);r=p['row'];controls.append(p)
  discord=r['MAPW']!=p['encrypted_map']['MAPW']
  if not(r['set_id']<16 or r['MAPW']or r['LATE5']or discord):continue
  selected+=1;got={**independent_map(p['pt']),**independent_late(p['ct'])};got['joint']=got['MAPW']and got['LATE5']
  for k,v in got.items():
   if r[k]!=v:errors.append((r['packet_id'],k,r[k],v))
  if cm(p['ct'],r)!=r['CMm5']:errors.append((r['packet_id'],'CMm5'))
  ct,_=encode(p['pt'],p['key']);inverse+=9
  if ct!=p['ct']:errors.append((r['packet_id'],'REENCRYPTION'))
  if r['set_id']<16 or discord:
   got,hits=independent_cipher_map(p['ct']);ct_ind+=1
   if got!=p['encrypted_map']:errors.append((r['packet_id'],'CIPHERTEXT_MAP',got,p['encrypted_map']))
   a,_=pack(p['ct']);hh=(Hit*2000)();n=NAT.discover(a,hh,2000)
   native=sorted(tuple(getattr(h,k)for k in ['i','j','s','t','u','v','d','n','rich','literal'])for h in hh[:n]);native_checks+=1
   if hits!=native:errors.append((r['packet_id'],'CIPHERTEXT_HIT_LIST'))
   if discord and not r['is_null']and len(cipher_witnesses)<4:cipher_witnesses.append(dict(packet_id=r['packet_id'],plaintext={k:r[k]for k in ['MAPW','text_M','text_R','text_J','text_largest','unused','confined']},ciphertext=got))
 rs=[p['row']for p in controls if not p['row']['is_null']];ns=[p['row']for p in controls if p['row']['is_null']];old=json.loads((P/'CONTROLS.json').read_text())
 if sum(r['joint']for r in rs)!=old['positive']['joint']or sum(r['joint']for r in ns)!=old['positive']['null_joint']:errors.append('CONTROL_COUNTS_REBUILD')
 if sum(r['MAPW']for r in rs)!=old['plaintext_transport']['plaintext_MAPW']or sum(p['encrypted_map']['MAPW']for p in controls if not p['row']['is_null'])!=old['plaintext_transport']['encrypted_isomorph_MAPW']:errors.append('TRANSPORT_REBUILD')
 f=json.loads((G/'control/formula.json').read_text());im=independent_map(f['source']['pt']);inull=independent_map(f['null_pt'])
 if im['text_M']!=21 or inull['text_M']!=0:errors.append('FORMULA_RECOUNT')
 pil=json.loads((P/'PILOT.json').read_text())['cells'];conf=json.loads((P/'CONFIRMATION.json').read_text())['cells']
 assert not pil and not conf and not screen['pilot_eligible']
 label=final_label(errors=old['errors']+errors,screen=rebuilt,pilot=pil,confirmation=conf)
 result=dict(passed=not errors,errors=errors,screen=receipt,sets_recounted=checked,all_saved_source_sets_reconstructed=sum(x['source_sets_reconstructed']for x in receipt.values()),control_packets_recounted=selected,independent_cipher_map_packets=ct_ind,independent_cipher_hit_lists=native_checks,independent_inverse_bodies=inverse,transport_witnesses=cipher_witnesses,formula_recount=dict(M=im['text_M'],null_M=inull['text_M']),tables_rebuilt_from_saved_rows=True,final_label=label,control_errors_retained=old['errors'],conditional_label_if_transport_were_valid=final_label(screen=rebuilt),seconds=charge('recount',t))
 save('RECOUNT.json',result);clock('STAGE6_CHECKPOINT',label=label,recount_errors=len(errors));return result
if __name__=='__main__':recount()
