"""Synthetic packet freeze; no Eye or historical input loader."""
from engrt949_native import *
from engrt949_domains import *
import re,urllib.request,collections,shutil
TOPO=([0,1,2,3,4,5,6,7,8],2,[([0,1,2],24,[0,1,2]),([3,4,5,6,7,8],5,[3,5,([4,6,7,8],9,[4,([6,7,8],20,[6,7,8])])])])
TREE=[(i,j,24 if i<3 and j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in (4,6,7,8)and j in (4,6,7,8)else 5)for i,j in itertools.combinations(range(9),2)]
BIDS=[1110,1206]
def sources():
 previous={x['book']:x for x in read(R/'SOURCES.json')['books']}if(R/'SOURCES.json').exists()else{}
 paths=['results/b2_engine_redteam_20261102/SOURCES.json','results/b2_engine_repair_20261102/BOOKS_R2.json','results/a27_speed_20261102/BOOKS.json','results/a27_speed_20261102/BOOKS_B2_R3.json','results/a27_speed_20261102/SOURCE_FREEZE.json','results/a30_speed_20261102/GATE_BOOKS.json','results/a30_legal_gate_20261102/BOOKS.json','results/a30_legal_rules4_20261102/BOOKS.json','results/a30_legal_rules4_20261102/GATE_BOOKS.json','results/short_rule_map_screen_20261102/BOOKS.json','results/short_rule_crib_20261102/SOURCES.json','results/h3_fullkey_20261102/BOOKS.json','results/small_key_gate_20261102/BOOKS.json']
 checked=[];matches=[]
 for rel in paths:
  p=ROOT/rel
  if not p.exists():continue
  x=read(p);txt=canon(x)
  for b in BIDS:
   # Reject exact decimal tokens, including source metadata object keys.
   if re.search(r'(?<![A-Za-z0-9.])'+str(b)+r'(?![A-Za-z0-9.])',txt):matches.append(dict(path=rel,book=b))
  checked.append(dict(path=rel,sha256=sha(p)))
 assert not matches,matches
 rows=[]
 for bid in BIDS:
  p=G/f'books/pg{bid}.txt';p.parent.mkdir(exist_ok=True);url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
  if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=45).read())
  raw=p.read_text(encoding='utf-8-sig');start=re.search(r'\*\*\* START OF .*?\*\*\*',raw);end=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert start and end
  text=' '.join(re.sub('[^a-z ]',' ',raw[start.end():end.start()].lower()).split());tp=G/f'books/text{bid}.txt';tp.write_text(text)
  rec=dict(book=bid,url=url,title=re.search(r'^Title:\s*(.*)',raw,re.M)[1],language=re.search(r'^Language:\s*(.*)',raw,re.M)[1],raw_sha256=sha(p),normalized_sha256=sha(tp),characters=len(text))
  if bid in previous:assert all(rec[k]==previous[bid][k]for k in ['raw_sha256','normalized_sha256']),('PUBLIC_BOOK_BYTES_CHANGED',bid)
  rows.append(rec)
 write(R/'SOURCES.json',dict(books=rows,audit=checked,matches=matches,audit_scope='Exact permitted source receipts for 918-946 plus 937/941 transitive disjoint audits and 946 excluded-book contract. 947/948 paths forbidden: not opened; 947 inherits 946 source package per owner context, 948 source audit unavailable by explicit prohibition.',book_choices_before_generation=True))

def natural(A,bid,seed):
 text=(G/f'books/text{bid}.txt').read_text();starts=[m.start()for m in re.finditer(r'(?<!\S)\S',text)];rng=random.Random(seed);cache={};out=['']*9;provenance=[]
 def window(n,trailing,exclude):
  if(n,trailing)not in cache:cache[n,trailing]=[s for s in starts if s+n<len(text)and(text[s+n-1]==' 'if trailing else text[s+n-1]!=' 'and text[s+n]==' ')]
  choices=[s for s in cache[n,trailing]if text[s]not in exclude];assert choices,(bid,n,trailing)
  s=choices[rng.randrange(len(choices))];return text[s:s+n],s
 def grow(node,begin,exclude=()):
  if isinstance(node,int):ids=[node];end=L[node];children=[]
  else:ids,end,children=node
  value,s=window(end-begin,bool(children),exclude)
  for b in ids:out[b]+=value;provenance.append(dict(body=b,target_start=begin,book=bid,source_start=s,length=len(value)))
  used=[]
  for child in children:used.append(grow(child,end,used))
  return value[0]
 grow(TOPO,0);abc=alphabet(A);pt=[[abc.index(ch)for ch in line]for line in out];geometry(pt,False)
 return pt,provenance

def geometry(packet,doubles=True):
 assert list(map(len,packet))==L
 assert all(packet[i][:n]==packet[j][:n]and packet[i][n]!=packet[j][n]for i,j,n in TREE)
 if doubles:assert all(a!=b for row in packet for a,b in zip(row,row[1:]))

def standin(seed):
 rng=random.Random(seed);packet=[[]for _ in L]
 def grow(node,start,exclude=()):
  if isinstance(node,int):ids=[node];end=L[node];children=[]
  else:ids,end,children=node
  last=packet[ids[0]][-1]if start else -1;seq=[]
  for t in range(end-start):
   options=[a for a in range(83)if a!=last and(t or a not in exclude)];last=rng.choice(options);seq.append(last)
  for b in ids:packet[b]+=seq
  used=[]
  for child in children:used.append(grow(child,end,used))
  return seq[0]
 grow(TOPO,0);blocks=[]
 for i,j,s,t,n in [(0,1,40,50,32),(6,7,50,60,35)]:
  # Repeated labels guarantee positive isomorph richness. No Eye block copied.
  cycle=rng.sample(range(83),12);seq=[cycle[(k*k+3*k+k//5)%12]for k in range(n)]
  for k in range(1,n):
   if seq[k]==seq[k-1]:seq[k]=cycle[(cycle.index(seq[k])+1)%12]
  while True:
   perm=list(range(83));rng.shuffle(perm);mapped=[perm[a]for a in seq]
   if seq[0]!=packet[i][s-1]and seq[-1]!=packet[i][s+n]and mapped[0]!=packet[j][t-1]and mapped[-1]!=packet[j][t+n]:break
   rng.shuffle(cycle);seq=[cycle[k%12]for k in range(n)]
  packet[i][s:s+n]=seq;packet[j][t:t+n]=mapped;blocks.append(dict(i=i,j=j,s=s,t=t,n=n,source='synthetic repeated-label block'))
 geometry(packet);return packet,blocks

class Hit(C.Structure):_fields_=[(x,C.c_int)for x in ['i','j','s','t','u','v','d','n','rich','literal']]+[('f',C.c_int*83)]
def null904(parent,seed):
 lib=C.CDLL(str(G/'null.dylib'));lib.discover881.argtypes=[P,P,C.c_int];lib.null759.argtypes=[P]*5+[C.c_uint64]+[P]*3
 flat=sum(parent,[]);hits=(Hit*4096)();n=lib.discover881(arr(flat),hits,4096);assert 0<=n<=4096
 mask=[0]*1027;fixed=[0]*1027
 for b,opening in enumerate([24,24,24,5,9,5,20,20,20]):
  for t in range(opening+1):fixed[OFF[b]+t]=1
 for h in hits[:n]:
  for b,t in [(h.i,h.s-1),(h.i,h.t),(h.j,h.u-1),(h.j,h.v)]:
   if 0<=t<L[b]:fixed[OFF[b]+t]=1
  for t in range(h.n):mask[OFF[h.i]+h.s+t]=mask[OFF[h.j]+h.u+t]=1
 out=(C.c_int*1027)();perm=(C.c_int*83)();info=(C.c_int*11)();rc=lib.null759(arr(flat),arr(mask),arr(fixed),arr(OFF),arr(L),seed,out,perm,info);assert rc==0,('NULL_BUILD',seed,rc)
 result=split(list(out));geometry(result);assert all(collections.Counter(a)==collections.Counter(b)for a,b in zip(parent,result));assert all(not fixed[p]or out[p]==flat[p]for p in range(1027));assert all(not mask[p]or out[p]==perm[flat[p]]for p in range(1027));changed=sum(x!=y for x,y in zip(flat,out));assert changed>=30
 for h in hits[:n]:
  a=result[h.i][h.s:h.t];b=result[h.j][h.u:h.v];f={};back={}
  assert all(f.setdefault(x,y)==y and back.setdefault(y,x)==x for x,y in zip(a,b))
 return result,dict(kernel='942 verbatim904/759',seed=seed,parent_sha256=digest(parent),blocks=n,changed=changed,mask_positions=sum(mask),fixed_positions=sum(fixed),histograms_preserved=True,no_doubles=True,all36_opening_forks=True,detected_isomorphs_preserved=True)

def build_aux():
 for stem in ['null759','detect759']:shutil.copyfile(ROOT/f'scripts/a30_speed942_{stem}.cpp',ROOT/f'scripts/engrt949_{stem}.cpp')
 subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/engrt949_null759.cpp'),str(ROOT/'scripts/engrt949_detect759.cpp'),'-o',str(G/'null.dylib')],check=True)
 source=(ROOT/'scripts/a30_speed942_engine.cpp').read_text();begin=source.index('static int partial942(');end=source.index('extern "C" int eval932',begin);single=source[begin:end].replace('static int partial942(','static int single949(').replace('bool allbodies,int&matched','int target949,bool allbodies,int&matched').replace('for(int b:bodyorder936){','for(int b:bodyorder936){if(b!=target949)continue;')
 adapter='''
extern "C" void profile949(const int*ct,const int*keys,uint64_t n,int*out){
 prepare942(ct);int plain[1027];
 for(uint64_t i=0;i<n;i++){
  const int*k=keys+8*i;int sorted[6]={0,1,2,3,4,5};sort(sorted,sorted+6,[&](int a,int b){return pair<int,int>{k[a],a}<pair<int,int>{k[b],b};});int r=0;while(!equal(sorted,sorted+6,col[r]))r++;
  start936(r,k[6],k[7]);for(int b=0;b<9;b++){int matched;unsigned used;single949(ct,k,63,plain,b,false,matched,used);out[9*i+b]=matched;}
 }
}
'''
 p=ROOT/'scripts/engrt949_depth.cpp';p.write_text(source+'\n// Diagnostic only: frozen search above unchanged.\n'+single+adapter)
 subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(p),'-o',str(G/'depth.dylib')],check=True)
 write(R/'AUX_BUILDS.json',dict(depth_source_sha256=sha(p),depth_binary_sha256=sha(G/'depth.dylib'),source_engine_unchanged_prefix=True,null_source_pins={s:sha(ROOT/f'scripts/engrt949_{s}.cpp')for s in ['null759','detect759']}))

def generate():
 assert read(R/'MUTANTS.json')['caught']>=10
 ind=Independent();rows=[];domains=[]
 for A in [27,30]:
  for ri,rule in enumerate(RULES):
   base=949100000+(A-27)*100000+ri*10000;plants=[]
   def save(kind,index,ct,key,extra):
    name=f'A{A}_{rule}_{kind}{index}';path=G/f'packets/{name}.json';payload=dict(id=name,A=A,rule=rule,kind=kind,index=index,ciphertext=ct,key=key,**extra);write(path,payload);rows.append(dict(id=name,A=A,rule=rule,kind=kind,path=str(path.relative_to(R)),sha256=sha(path),seed=extra['seed']))
    # All remaining keyword coordinates are full alphabet; affine/route restriction is explicit.
    r=routeof(key[:6]);other=(r+1)%720;labels=[[r,key[6],key[7]],[r,key[6],(key[7]+1)%83],[other,key[6],key[7]]];fixed=key[:2]+[-1]*4
    keys=domainkeys(A,labels,fixed);kp=G/f'domains/{name}_fixed2.json';write(kp,keys)
    domains.append(dict(id=name+'_fixed2',packet=name,A=A,rule=rule,labels=labels,fixed=fixed,domain=A,lo=0,hi=len(keys),key_file=str(kp.relative_to(R)),key_sha256=sha(kp),keys=len(keys),kind='supplied2_full_alphabet_selected_labels'))
    return name
   for j,bid in enumerate(BIDS):
    pt,provenance=natural(A,bid,base+j*100);rng=random.Random(base+j*100+1)
    w=[14]*6 if j==0 else [A-2,A-2,1,1,A-2,A-2];key=w+[rng.randrange(1,83),rng.randrange(83)];ct=ind.encrypt(A,rule,pt,key);geometry(ct)
    name=save('PLANT',j,ct,key,dict(seed=base+j*100,book=bid,provenance=provenance,plaintext=pt));plants.append((name,ct,key,pt))
   for j in range(2):
    parent,blocks=standin(base+500+j*100);cipher,certificate=null904(parent,base+501+j*100);name=save('EYESHAPED',j,cipher,plants[j][2],dict(seed=base+501+j*100,synthetic_parent_sha256=digest(parent),isomorph_blocks=blocks,certificate=certificate));write(G/f'parents/{name}.json',parent)
   for j,b in enumerate([0,8]):
    _,ct,key,pt=plants[j];changed=[x[:]for x in ct];t=L[b]-1
    for face in range(83):
     changed[b][t]=face;_,depth=ind.decode(A,rule,changed,key)
     if depth[b]==t:break
    assert all(depth[q]==L[q]for q in range(9)if q!=b)
    save('NEARMISS',j,changed,key,dict(seed=base+800+j,changed_body=b,changed_position=t,known_key_legal_on_eight_bodies=True,known_key_depths=depth))
   for j,cycle in enumerate([[0],[6],[0,6],[0,6,12],[0,26],[6,12,18]]):
    pt=[[cycle[t%len(cycle)]for t in range(n)]for n in L];key=[13]*6+[7,11];ct=ind.encrypt(A,rule,pt,key);save('ADV',j,ct,key,dict(seed=base+900+j,cycle=cycle,source='937 six repetitive plaintext cycles; fresh physical ciphertext for each rule and alphabet'))
   # Explicit late-body dependency stress in addition to the requested 12 packets.
   pt=[[0]*n for n in L];pt[-1]=[t%A for t in range(L[-1])];key=[2,7,11,13,17,19]+[7,11];ct=ind.encrypt(A,rule,pt,key)
   save('LATEBIND',0,ct,key,dict(seed=base+950,early_eight_plaintext_symbols=[0],last_body_symbols=list(range(A)),stress='coordinates unused by early plaintext letters are first exercised in final body; H3 intrinsically depends on all six at each active action'))
   # Eight unfixed full-width windows on both a plant and a zero-biased parent.
   for parentname in [plants[0][0],f'A{A}_{rule}_EYESHAPED0']:
    packet=read(G/f'packets/{parentname}.json');key=packet['key'];r,rank,total=rankword(A,key[:6]);rng=random.Random(base+1000)
    anchors=[0,total-128,max(0,rank-64),rank]+[rng.randrange(max(1,total-128))for _ in range(4)]
    for j,anchor in enumerate(anchors):
     lo=min(max(0,anchor),max(0,total-128));hi=min(total,lo+128);labels=[[r,key[6],key[7]]];keys=sorted(unrank(A,r,i)+(key[6],key[7])for i in range(lo,hi));name=parentname+f'_shard{j}';kp=G/f'domains/{name}.json';write(kp,keys)
     domains.append(dict(id=name,packet=parentname,A=A,rule=rule,labels=labels,fixed=[-1]*6,domain=A,lo=lo,hi=hi,key_file=str(kp.relative_to(R)),key_sha256=sha(kp),keys=len(keys),kind='full_width_shard',selection=['keyword_boundary_start','keyword_boundary_end','around_true_key','starts_at_true_key','fixed_seed_random','fixed_seed_random','fixed_seed_random','fixed_seed_random'][j],seed=base+1000))
 write(R/'PACKETS.json',dict(label='FROZEN',rows=rows,domains=domains,packet_count=len(rows),domain_count=len(domains),all_frozen_before_main_compare=True,source_sha256=sha(R/'SOURCES.json'),mutants_sha256=sha(R/'MUTANTS.json'),ciphertext_source='synthetic only',affine_scope='selected explicit labels, not all affine maps',known_opening_metadata_only=True))
 clock('stage3_packets_frozen',packets=len(rows),domains=len(domains))

def supplement():
 assert not(R/'SUPPLEMENT_PACKETS.json').exists()
 ind=Independent();rows=[];domains=[]
 for A in [27,30]:
  for ri,rule in enumerate(RULES):
   for j,bid in enumerate(BIDS):
    seed=949700000+(A-27)*50000+ri*1000+j*100;rng=random.Random(seed);pt,provenance=natural(A,bid,seed);word=rng.sample(range(A),6);key=word+[rng.randrange(1,83),rng.randrange(83)];ct=ind.encrypt(A,rule,pt,key);geometry(ct)
    name=f'A{A}_{rule}_STRICT{j}';path=G/f'packets/{name}.json';write(path,dict(id=name,A=A,rule=rule,kind='STRICT',seed=seed,ciphertext=ct,key=key,plaintext=pt,book=bid,provenance=provenance))
    rows.append(dict(id=name,A=A,rule=rule,kind='STRICT',path=str(path.relative_to(R)),sha256=sha(path),seed=seed))
    r,rank,total=rankword(A,word);labels=[[r,key[6],key[7]],[(r+1)%720,key[6],key[7]],[r,key[6],(key[7]+1)%83]];fixed=[-1]*6;coords=[ri%6,(ri+3)%6]
    for c in coords:fixed[c]=word[c]
    keys=domainkeys(A,labels,fixed);kp=G/f'domains/{name}_fixed2.json';write(kp,keys);domains.append(dict(id=name+'_fixed2',packet=name,A=A,rule=rule,labels=labels,fixed=fixed,domain=A,lo=0,hi=len(keys),key_file=str(kp.relative_to(R)),key_sha256=sha(kp),keys=len(keys),kind='supplied2_full_alphabet_selected_labels',supplied_coordinates=coords))
    for k,anchor in enumerate([0,total-128,max(0,rank-64),rng.randrange(max(1,total-128))]):
     lo=min(max(0,anchor),max(0,total-128));hi=min(total,lo+128);keys=sorted(unrank(A,r,i)+(key[6],key[7])for i in range(lo,hi));did=name+f'_shard{k}';kp=G/f'domains/{did}.json';write(kp,keys)
     domains.append(dict(id=did,packet=name,A=A,rule=rule,labels=[[r,key[6],key[7]]],fixed=[-1]*6,domain=A,lo=lo,hi=hi,key_file=str(kp.relative_to(R)),key_sha256=sha(kp),keys=len(keys),kind='full_width_shard',seed=seed,selection=['start','end','around_true_key','random'][k]))
 write(R/'SUPPLEMENT_PACKETS.json',dict(label='FROZEN',rows=rows,domains=domains,packet_count=len(rows),domain_count=len(domains),main_freeze_unchanged_sha256=sha(R/'PACKETS.json'),reason='Coverage audit: add fresh strict random column orders and supplied coordinates away from 0,1; no main failure motivated this addendum.',all_frozen_before_supplement_compare=True))
 clock('stage3_supplement_frozen',packets=len(rows),domains=len(domains))

if __name__=='__main__':stage('stage3_'+sys.argv[1],{'sources':sources,'build_aux':build_aux,'generate':generate,'supplement':supplement}[sys.argv[1]])
