"""Full pinned1172 literal puzzle menu, frozen interleave, no scheduler writes."""
from tc1177_common import *
from tc1177_prefilter import Prefilter,numeric,tables
from tc1177_reference import encrypt,public_charts
from tc1177_run import call,child
PACKET_SHA='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
def freeze():
 clock('stage1_freeze_before')
 d=read(ROOT/'results/toffcrib_1172_20261107/REQUEST_DRAFT_1172_READY.json')
 for p in d['pins']:assert pin(ROOT/p['path'])==p
 for field,filename in [('menu','MENU4096.json'),('decoy','DECOYS4096.json')]:
  src=ROOT/d[field]['path'];(G/'menu'/filename).write_bytes(src.read_bytes())
 menu=read(G/'menu/MENU4096.json');decoy=read(G/'menu/DECOYS4096.json');assert len(menu)==len(decoy)==4096
 order=[(k,i)for k in ('menu','decoy')for i in range(4096)];random.Random(1177500002).shuffle(order);write(G/'menu/INTERLEAVE.json',order)
 indices=list(range(4096));random.Random(1177300100).shuffle(indices);write(G/'menu/NULL_MENU512.json',[menu[i]for i in indices[:512]])
 write(R/'FREEZE1177M.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),authorization='Owner-directed full1172 C12 opening-menu route, previously gated1169; no ciphertext-only recovery permission.',menu=pin(G/'menu/MENU4096.json'),decoy=pin(G/'menu/DECOYS4096.json'),draft_null64=d['null_menu64'],null512=pin(G/'menu/NULL_MENU512.json'),order=pin(G/'menu/INTERLEAVE.json'),order_seed=1177500002,null_selection_seed=1177300100,parent_seeds=[1177300000,1177300001],order_description='One frozen random interleave of4096real+4096decoy, then512same frozen entries on each of two fresh strict parent nulls.',solver='Pinned1172 CP-SAT and phase-image prefilter, owned copies, one numerical worker',internal_seconds=590,child_seconds=600,total_full_call_seconds=1500,admission='Each full600second cap must fit in remaining total full-call budget and Stage1boundary; uncalled survivors remain UNRUN. Every entry receives prefilter regardless.',stage1_boundary=(START+dt.timedelta(minutes=40)).isoformat(),packet_sha256=PACKET_SHA,readability='Read every sealed SAT in full; A27v3 report-only. Equal real/decoy rates supply no Eye-specific claim.',code=[pin(p)for p in sorted((ROOT/'scripts').glob('tc1177_*.py'))],requires_push_before_eye=True))
 clock('stage1_freeze_complete')
def import_once():
 # Exactly one original-source read, followed by one owned cached packet.
 p=ROOT/'data/derived/messages.json';raw=p.read_bytes();s=hashlib.sha256(raw).hexdigest();assert s=='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
 x=json.loads(raw)['messages'];ct=[x[n]['values'][1:]for n in ['east1','west1','east2','west2','east3','west3','east4','west4','east5']];rawct=(json.dumps(dict(ciphertext=ct),sort_keys=True,indent=2)+'\n').encode();assert hashlib.sha256(rawct).hexdigest()==PACKET_SHA
 assert list(map(len,ct))==L
 write(G/'inputs/eye_once.json',dict(ciphertext=ct));write(R/'EYE_IMPORT1177.json',dict(source=str(p.relative_to(ROOT)),source_sha256=s,packet_sha256=PACKET_SHA,utc=dt.datetime.now(dt.timezone.utc).isoformat(),original_source_reads=1,freeze_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),cache=pin(G/'inputs/eye_once.json')))
 return ct
def parent(ct,seed):
 ip=G/f'inputs/parent_{seed}.json';op=G/f'outputs/parent_{seed}.json'
 if op.exists():return read(op)
 write(ip,dict(parent=ct,seed=seed));m=child('scripts/tc1177_nulls.py',[ip,op],f'parent_{seed}',120)
 assert m['reason']=='EXIT'and op.exists(),m
 z=read(op);assert z['status']=='PASS',z;return z
def review(z,tag):
 text=[''.join(ABC[a]for a in r)for r in z['plaintext']]
 from tc1177_readability import score
 return dict(tag=tag,text=text,A27_v3_report_only=score(z['plaintext']),full_text_review='PENDING')
def main():
 clock('stage1_start')
 f=read(R/'FREEZE1177M.json')
 for p in f['code']:assert pin(ROOT/p['path'])==p,p
 head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();subprocess.run(['git','fetch','origin','main'],check=True);assert subprocess.run(['git','merge-base','--is-ancestor',head,'origin/main']).returncode==0
 ct=read(G/'inputs/eye_once.json')['ciphertext']if(R/'EYE_IMPORT1177.json').exists()else import_once()
 nulls=[parent(ct,1177300000+i)for i in range(2)]
 write(R/'MENU_PARENTS1177.json',dict(rows=[dict(seed=1177300000+i,artifact=pin(G/f'outputs/parent_{1177300000+i}.json'),certificate=z['certificate'])for i,z in enumerate(nulls)]))
 banks={k:read(ROOT/f[field]['path'])for k,field in [('menu','menu'),('decoy','decoy'),('parent0','null512'),('parent1','null512')]}
 targets=dict(menu=ct,decoy=ct,parent0=nulls[0]['ciphertext'],parent1=nulls[1]['ciphertext']);pfs={k:Prefilter(v)for k,v in targets.items()};tables()
 order=read(ROOT/f['order']['path'])+[(k,i)for k in ('parent0','parent1')for i in range(512)];rows=[];fulltime=0;reviews=[]
 rowsfile=G/'MENU_ROWS1177.jsonl'
 # All entries are screened in this step, even those completed historically.
 for pos,(kind,i)in enumerate(order):
  e=banks[kind][i];pre=pfs[kind].run(numeric(e['prefixes']));tag=f'menu_{kind}_{i:04d}';row=dict(kind=kind,index=i,entry_id=e['id'],entry_sha256=digest(e),prefilter=pre)
  if pre['status']=='UNSAT':row.update(status='UNSAT',proof='Exact sound prefilter')
  elif fulltime+600>1500 or (START+dt.timedelta(minutes=40)-dt.datetime.now(dt.timezone.utc)).total_seconds()<620:row.update(status='UNRUN',reason='Full600second frozen cap does not fit remaining full-call or stage budget')
  else:
   tick=time.monotonic();z=call(dict(name='TOFFOLI19',ct=targets[kind],crib=numeric(e['prefixes']),seconds=590,horizons=True),tag,600);fulltime+=time.monotonic()-tick;seal=pin(G/f'outputs/{tag}.json');row.update(status=z['status'],output=seal)
   write(G/f'outputs/SEAL_{tag}.json',dict(output=seal,input=pin(G/f'inputs/{tag}.json'),utc=dt.datetime.now(dt.timezone.utc).isoformat()))
   if z['status']=='SAT':
    assert encrypt(z['plaintext'],z['key'],z['sigma'],public_charts())==targets[kind];row['independent_reencryption']=True;reviews.append(review(z,tag));write(R/'MENU_SAT_REVIEWS1177.json',dict(rows=reviews));print('SAT_REVIEW',canon(reviews[-1]),flush=True)
  rows.append(row)
  with rowsfile.open('a')as out:out.write(canon(row)+'\n')
  if pos%256==255:
   summary(rows,fulltime,len(order));print('MENU_PROGRESS',pos+1,'full_call_seconds',fulltime,flush=True)
 summary(rows,fulltime,len(order));unrun=[dict(kind=r['kind'],index=r['index'],entry_sha256=r['entry_sha256'])for r in rows if r['status']=='UNRUN'];write(R/'REQUEST_DRAFT_1177_MENU_READY.json',dict(status='READY'if unrun else'EMPTY_COMPLETE',unsubmitted=True,remaining=unrun,freeze=pin(R/'FREEZE1177M.json'),command=[PY,'-B','scripts/tc1177_menu_continue.py'],note='No scheduler submission; continuation only under same freeze and later available in-step time.'))
 clock('stage1_complete',counts=read(R/'MENU1177.json')['counts'])
def summary(rows,seconds,total):write(R/'MENU1177.json',dict(total=total,completed=len(rows),full_call_seconds=seconds,counts={k:dict(collections.Counter(r['status']for r in rows if r['kind']==k))for k in ('menu','decoy','parent0','parent1')},prefilter_unsat=sum(r['prefilter']['status']=='UNSAT'for r in rows),full_calls=sum('output'in r for r in rows),rows=pin(G/'MENU_ROWS1177.jsonl')if(G/'MENU_ROWS1177.jsonl').exists()else None))
if __name__=='__main__':freeze()if'--freeze'in sys.argv else main()
