"""Independent TCDECK replay of seeds, physical witnesses, scores and seals."""
from td1292_run import *

def projection(packet,key):
 n=packet['n'];lookup={r:j for j,r in enumerate(packet['readers'])};push=[inverse([(v+1)%n for v in t]) for t in key['T']]
 tables=np.load(G/f'lm_{packet["language"]}.npz');rows=[];objective=0.;lm=0.;hits=0;known=0
 def lp(text,x):
  k=min(4,len(text)+1);return float(tables[f'lp{k}'][tuple((text+[x])[-k:])])
 for ct,crib in zip(packet['ciphertext'],packet['crib']):
  pos=inverse(key['q']);text=[]
  for y,forced in zip(ct,crib):
   r=pos[y];x=lookup.get(r,-1)
   if x>=0:hits+=1
   else:objective-=12
   if forced is not None:
    if r==packet['readers'][forced]:objective+=20;known+=1
    else:
     d=abs(r-packet['readers'][forced]);objective-=.3*min(d,n-d)
    x=forced
   elif x<0:x=max(range(27),key=lambda j:lp(text,j))
   val=lp(text,x);lm+=val;objective+=val;text.append(x);pos=[push[x][v] for v in pos]
  rows.append(text)
 return dict(plaintext=rows,objective=objective,lm=lm,reader_hits=hits,crib_hits=known)

def run():
 clock('audit_before');protocol=read(R/'PROTOCOL.json')
 for p in protocol['pins']:assert pin(ROOT/p['path'])==p
 for p in protocol['inherited']['inherited']:assert pin(ROOT/p['path'])==p
 regenerated=[];records=[json.loads(x) for x in (R/'INPUTS.jsonl').read_text().splitlines()]
 for rec in records:
  tag=rec['tag'];p=read(G/'inputs'/(tag+'.json'));ans=read(G/'answers'/(tag+'.json'));b=next(b for b in read(R/'RESERVATIONS1292.json')['books'] if b['id']==ans['book'])
  pt,draws=source((ROOT/b['body']['path']).read_text(),ans['seed'],ans['kind']=='shuffled');key,tries=keygen(ans['seed']+10**13,p['n'])
  assert pt==ans['plaintext'] and draws==ans['draw_offsets'] and key==ans['key'] and tries==ans['rejection_attempts'];assert encrypt(pt,key,p['n'])==p['ciphertext'];assert decrypt(p['ciphertext'],key,p['n'])==pt
  assert pin(G/'inputs'/(tag+'.json'))==rec['input'];assert pin(G/'answers'/(tag+'.json'))==rec['answer'];regenerated.append(tag)
 rows=read(R/'SUMMARY.json')['rows'];checked=[]
 for row in rows:
  tag=row['tag'];out=read(G/'outputs'/(tag+'.json'));p=read(G/'inputs'/(tag+'.json'));ans=read(G/'answers'/(tag+'.json'));seal=read(R/(row['seal']+'.json'));s=next(s for s in seal['rows'] if s['tag']==tag)
  assert pin(G/'outputs'/(tag+'.json'))==s['output']
  if 'key' not in out:continue
  assert legal(out['key'],p['n']);e=projection(p,out['key'])
  for k in ('objective','lm'):assert abs(e[k]-out[k])<1e-7,(tag,k)
  for k in ('plaintext','reader_hits','crib_hits'):assert e[k]==out[k],(tag,k)
  assert certificate(p,out['key'],out['plaintext'])==row['certified'];assert sum(x==y for r,t in zip(out['plaintext'],ans['plaintext']) for x,y in zip(r,t))==row['characters_correct']
  assert sum(x==y for x,y in zip(out['key']['q'],ans['key']['q']))==row['names_correct'];assert out['seconds']<=CAP
  assert row['success']==(row['certified'] and row['characters_correct']>=1007)
  checked.append(tag)
 fresh=[r for r in rows if r['tag'].startswith('fresh')]
 if fresh:
  latestseal=max(read(R/(r['seal']+'.json'))['sealed_utc'] for r in fresh)
  earliestgrade=min(read(R/('GRADE_'+'_'.join(s['tag'] for s in read(R/(r['seal']+'.json'))['rows'])+'.json'))['graded_utc'] for r in fresh)
  assert latestseal<earliestgrade
 children=[json.loads(x) for x in (R/'CHILDREN.jsonl').read_text().splitlines()];launched=[x['pid'] for x in children if x['event'] in ('launch','native_launch')];reaped=[x['pid'] for x in children if x['event'] in ('reap','native_reap')];assert collections.Counter(launched)==collections.Counter(reaped)
 dump('AUDIT',dict(status='PASS',utc=utc(),regenerated_seed_packets=regenerated,selected_outputs_independently_replayed=checked,character_checks=len(checked)*1027,pins_equal=True,all_launched_children_reaped=len(launched),fresh_all_outputs_sealed_before_grading=True if fresh else None,scope='Independent Python glyph push, full deck pull re-encryption, objective recount including forced invalid projections; no solver rerun and no Eye access.'))
 bulk=[]
 for p in sorted(G.rglob('*')):
  if p.is_file() and p.name!='.gitignore':bulk.append(pin(p))
 dump('BULK_MANIFEST',dict(utc=utc(),files=bulk,total_bytes=sum(x['bytes'] for x in bulk),ignored_by='generated/td1292/.gitignore contains *',commands=[f'{PY} -B scripts/td1292_run.py (new empty owned output directory; uses original1283 books from lane1 read-only)','clang++ -O3 -std=c++17 scripts/tq1283_search.cpp -o generated/td1292/search',f'{PY} -B scripts/td1292_audit.py'],dependencies=dict(python=sys.version,numpy=np.__version__),note='Historical public source bodies and requestedFI75 replay input/answer copied from exact pinned lane1 paths; newly reserved public URLs are inRESERVATIONS1292. Annealer outcomes are timed, so regeneration establishes input/equation reproducibility, not bit-identical timed search.'))
 clock('audit_after');print(json.dumps(read(R/'AUDIT.json')))

if __name__=='__main__':run()
