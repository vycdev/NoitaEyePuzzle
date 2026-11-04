"""Fresh-book inventory, sealed1x ladder, and its conditional stop decision."""
from n1x995_common import *
import urllib.request,unicodedata
from n1x995_source import packet,provenance
from n1x995_physical_a4 import encrypt as enc_a4
from n1x995_physical_cl import encrypt as enc_cl,decode as dec_cl
from n1x995_models import pull
from n1x995_nulls import null904

def metadata(x):
 ids=set();hashes=set()
 def walk(z):
  if isinstance(z,dict):
   for k,v in z.items():
    if str(k).isdigit()and 100<int(k)<100000:ids.add(int(k))
    walk(v)
  elif isinstance(z,list):
   for v in z:walk(v)
  elif type(z)is int and 10<z<100000:ids.add(z)
  elif isinstance(z,str):
   hashes.update(re.findall(r'(?<![0-9a-f])[0-9a-f]{64}(?![0-9a-f])',z));ids.update(map(int,re.findall(r'(?:/ebooks/|/epub/|(?:text|pg|A27_|A30_))(\d{3,6})',z)))
 walk(x);return ids,hashes
def inventory():
 ref=os.environ.get('N1X995_SOURCE_REF','origin/main')
 if ref=='origin/main':subprocess.run(['git','fetch','origin','main'],check=True,capture_output=True)
 roots=subprocess.check_output(['git','ls-tree','--name-only',ref+':results'],text=True).splitlines()
 selected=set(r['path']for r in read(ROOT/'results/fn_beam_977_20261103/SOURCE_FREEZE.json')['registries']if r['path'].startswith('results/')and'/generated/'not in r['path']and'jl964'not in r['path']and'joint_long_964'not in r['path']and'EYE'not in Path(r['path']).name.upper())
 for root in roots:
  if 'jl964'in root or'joint_long_964'in root:continue
  if not(re.search(r'_(?:95[89]|96\d|97\d|98\d|99[0-4])_2026110[34]$',root)or root=='marathon66_20261103'):continue
  paths=subprocess.check_output(['git','ls-tree','-r','--name-only',ref,'--','results/'+root],text=True).splitlines()
  selected.update(p for p in paths if re.search(r'/[^/]*(?:SOURCE|BOOK|FRESHNESS)[^/]*\.json$',p)and'/generated/'not in p and'EYE'not in Path(p).name.upper())
 rows=[];ids=set();hashes=set()
 for p in sorted(selected):
  raw=subprocess.check_output(['git','show',ref+':'+p]);obj=json.loads(raw);a,b=metadata(obj);ids|=a;hashes|=b;rows.append(dict(path=p,sha256=hashlib.sha256(raw).hexdigest(),ids=sorted(a),hashes=sorted(b)))
 return ids,hashes,rows
def fresh(count=4):
 ids,hashes,rows=inventory();write(G/'source_inventory995.json',rows);chosen=[];rejected=[];download_start=time.monotonic()
 for bid in range(42001,42300):
  assert time.monotonic()-download_start<600 and elapsed()+1200<9300,'STAGE3_SOURCE_TIME_BUDGET'
  if bid in ids:rejected.append(dict(book=bid,reason='reserved ID'));continue
  try:
   p=G/'books'/f'pg{bid}.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
   if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=20).read())
   raw=p.read_text(encoding='utf-8-sig');begin=re.search(r'\*\*\* START OF .*?\*\*\*',raw);end=re.search(r'\*\*\* END OF .*?\*\*\*',raw);lang=re.search(r'^Language:\s*(.*)',raw,re.M)
   assert begin and end and lang and lang[1].strip()=='English','header/language'
   body=unicodedata.normalize('NFC',raw[begin.end():end.start()].lower());text=''.join(c for c in body if c in ABC);assert len(text)>30000,'short'
   norm=hashlib.sha256(text.encode()).hexdigest();collapsed=hashlib.sha256(' '.join(re.sub('[^a-z]+',' ',body).split()).encode()).hexdigest();assert norm not in hashes and collapsed not in hashes,'hash collision'
   (G/'books'/f'A27_{bid}.txt').write_text(text);chosen.append(dict(book=bid,url=url,title=re.search(r'^Title:\s*(.*)',raw,re.M)[1].strip(),raw_sha256=sha(p),normalized_sha256=norm,collapsed_sha256=collapsed,characters=len(text)));ids.add(bid);hashes|={norm,collapsed}
  except Exception as e:rejected.append(dict(book=bid,reason=str(e)))
  if len(chosen)==count:break
 assert len(chosen)==count,'PUBLIC_BOOKS_UNAVAILABLE'
 write(R/'FRESHNESS995.json',dict(chosen=chosen,rejected=rejected,committed_source_lists=len(rows),metadata_files=[dict(path=x['path'],sha256=x['sha256'])for x in rows],inventory_sha256=sha(G/'source_inventory995.json'),origin=subprocess.check_output(['git','rev-parse',os.environ.get('N1X995_SOURCE_REF','origin/main')],text=True).strip(),rule='IDs and normalized plus collapsed hashes disjoint from committed958-994metadata and inherited977reservations. Forbidden964job paths excluded from direct reads; inherited reservations retained.'))
 return chosen
def decode_a4(ct,word,q):
 out=[]
 for body in ct:
  d=list(range(83));row=[]
  for lab in body:
   a=next((a for a in range(27)if d[3*a]==q[lab]),None);assert a is not None
   row.append(a);d=[d[p]for p in pull('M61_A4',tuple(word),a)]
  out.append(row)
 assert enc_a4('M61_A4',word,q,out)==ct;return out
def main():
 if (G/'REVISION_PENDING995.json').exists():clock('stage3_deferred_for_controlled_implementation_repair');return
 clock('stage3_begin');best=read(R/'BEST995.json');v=best['ladder_variant'];pilot=read(R/'PILOT995.json')['variants'];cost=read(R/'WRONG_COST995.json')['rows'];clcost=[x for x in cost if x['model']=='CL']
 # Check the transferred A4 generator against991's separate physical law,
 # including complete positive controls for the actually selected consumer.
 from n1x995_models import encode
 adapter_rows=[];adapter_characters=0;rng=random.Random(995290000)
 for k in range(1000):
  word=[rng.randrange(27),rng.randrange(27),0,0];q=list(range(83));rng.shuffle(q);pt=[[rng.randrange(27)for _ in range(rng.randrange(1,80))]for _ in range(rng.randrange(1,10))]
  assert encode('M61_A4',word,q,pt)==enc_a4('M61_A4',word,q,pt);adapter_characters+=sum(map(len,pt))
 for i in range(4):
  ans=read(S981/f'answers/whole{i}.json');pt=ans['source']['plaintext'];word=[rng.randrange(27),rng.randrange(27),0,0];q=list(range(83));rng.shuffle(q);ct=enc_a4('M61_A4',word,q,pt)
  got,s=solve(f'adapter_A4_whole{i}',ct,pt,model='A4',cap=60,variant=v,seed=995210000+v if v else 0,backend='cp'if v==3 else'baseline'if v==0 else'cpp');assert s['status']=='EXHAUSTIVE'and any(w['keyword']==word and enc_a4('M61_A4',word,w['q'],pt)==ct for w in got);adapter_rows.append(s)
 seal('A4_ADAPTER_OUTPUT_SEAL995.json',adapter_rows);write(R/'A4_ADAPTER995.json',dict(passed=True,random_triples=1000,characters=adapter_characters,whole_text_controls=4,rows=adapter_rows))
 clforecast=max(x['seconds']for x in clcost)*531441
 priors=['A4']
 if any(x['label']=='VAR_CUTS_1X'for x in pilot)and all(x['status']=='EMPTY'for x in clcost)and clforecast<1800:priors.append('CL')
 write(R/'LADDER_FREEZE995.json',dict(priors=priors,variant=v,cap=60,call_order=['plant','wrong','null0','null1'],seeds='source995300000+100j+i; key995301000+100j+i; wrong995302000+100j+i; null995310000+100j+2i+k',source_law='991conditioned=False,36forks and18copied passages,151opening letters only',cl_keyword_forecast_seconds=clforecast,cl_skipped='CL requires VAR_CUTS_1X and full531441wrongword forecast<1800s',selection='lexicographically smallest(keyword,q)complete witness; all outputs sealed before evaluator answer access',labels=read(R/'LABELS995.json')['ladder']))
 books=fresh(4*len(priors));clock('stage3_sources_checkpoint',books=[b['book']for b in books]);jobs=[]
 for j,prior in enumerate(priors):
  for i in range(4):
   bid=books[4*j+i]['book'];src=packet('A27',bid,995300000+100*j+i);assert provenance(src)==1027
   assert len(src['pairs'])==18;pt=src['plaintext'];validate_framing(pt)
   for b,s,c,t,n in src['pairs']:assert pt[b][s:s+n]==pt[c][t:t+n]
   rng=random.Random(995301000+100*j+i);word=[rng.randrange(27),rng.randrange(27),0,0]if prior=='A4'else[rng.randrange(27)for _ in range(4)];q=list(range(83));rng.shuffle(q)
   ct=enc_a4('M61_A4',word,q,pt)if prior=='A4'else enc_cl(pt,word,q);validate_framing(ct)
   wrong=packet('A27',bid,995302000+100*j+i);provenance(wrong);cr=[t[:n]for t,n in zip(pt,OPEN)];wcr=[t[:n]for t,n in zip(wrong['plaintext'],OPEN)];assert cr!=wcr and sum(map(len,cr))==151
   name=f'fresh_{prior}_{i}';answer=dict(source=src,word=word,q=q);write(G/'answers'/(name+'.json'),answer)
   write(G/'inputs'/(name+'_packet.json'),dict(cipher=ct,crib=cr,wrong=wcr,book=bid,opening_checks=36,copied_passages=18))
   jobs.append(dict(name=name+'_plant',cipher=ct,crib=cr,model=prior));jobs.append(dict(name=name+'_wrong',cipher=ct,crib=wcr,model=prior))
   for k in range(2):
    null,cert=null904(ct,995310000+100*j+2*i+k,src['pairs']);assert null is not None and cert['label']=='NULL_CERTIFIED'
    write(G/'inputs'/(name+f'_null{k}_certificate.json'),cert);jobs.append(dict(name=name+f'_null{k}',cipher=null,crib=cr,model=prior))
 write(R/'LADDER_INPUT_SEAL995.json',dict(rows=[dict(name=x['name'],packet_sha256=digest(x))for x in jobs],answer_directory=str(G/'answers'),answers_excluded_from_solver=True))
 rows=[]
 for job in jobs:
  _,s=solve(**job,cap=60,variant=v,seed=995210000+v if v else 0,backend='cp'if v==3 else'baseline'if v==0 else'cpp');rows.append(s)
 seal('LADDER_OUTPUT_SEAL995.json',rows)
 grades=[]
 for prior in priors:
  positives=0;negatives=True;detail=[]
  for i in range(4):
   base=f'fresh_{prior}_{i}';answer=read(G/'answers'/(base+'.json'));packetdata=read(G/'inputs'/(base+'_packet.json'));local=[]
   for kind in ['plant','wrong','null0','null1']:
    s=next(r for r in rows if r['name']==base+'_'+kind);got=[json.loads(x)for x in(G/'outputs'/(s['name']+'.jsonl')).read_text().splitlines()][:-1];exact=False
    if kind=='plant'and got:
     selected=min(got,key=lambda x:(x['keyword'],x['q']));text=decode_a4(packetdata['cipher'],selected['keyword'],selected['q'])if prior=='A4'else dec_cl(packetdata['cipher'],selected['keyword'],selected['q']);exact=text==answer['source']['plaintext']
    if kind=='plant':positives+=exact
    else:negatives &=s['status']=='EMPTY'and not got
    ordinal=answer['word'][0]*27+answer['word'][1]if prior=='A4'else sum(v*27**(3-k)for k,v in enumerate(answer['word']))
    truth_location='exhausted'if s['keywords_finished']>ordinal else'active_at_cap'if s['keywords_started']>ordinal else'not_reached'
    local.append(dict(kind=kind,status=s['status'],keys=len(got),exact=exact,seconds=s['wall_seconds'],keywords_finished=s['keywords_finished'],keywords_started=s['keywords_started'],nodes=s['nodes'],true_keyword_ordinal_zero_based=ordinal,true_keyword_location=truth_location))
   detail.append(dict(plant=i,calls=local))
  label='P_1X'if positives>=3 and negatives else'P_NONE';grades.append(dict(prior=prior,label=label,exact=positives,all_negatives_empty=negatives,rows=detail))
 write(R/'LADDER995.json',dict(grades=grades,cl_forecast_seconds=clforecast,cl_attempted='CL'in priors,outputs_sealed_before_grading=True));clock('stage3_complete',labels=[(x['prior'],x['label'])for x in grades])
 #Freshness closes against newly committed concurrent-lane reservations.
 ids,hashes,inv=inventory();write(G/'source_inventory_close995.json',inv);bad=[x['book']for x in books if x['book']in ids or x['normalized_sha256']in hashes or x['collapsed_sha256']in hashes];write(R/'FRESHNESS_CLOSE995.json',dict(collision_books=bad,credited=not bad,source_lists=len(inv),inventory_sha256=sha(G/'source_inventory_close995.json'),origin=subprocess.check_output(['git','rev-parse',os.environ.get('N1X995_SOURCE_REF','origin/main')],text=True).strip()))
if __name__=='__main__':main()
