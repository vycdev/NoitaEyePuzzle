import os,json,hashlib,sys,pathlib,collections,itertools,time,datetime,subprocess,math,statistics
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')
P=pathlib.Path(__file__).resolve().parent; G=P/'generated'; G.mkdir(exist_ok=True)
START=1793290613 # replaced by parsed UTC below
START=datetime.datetime.fromisoformat('2026-10-29T16:16:53+00:00').timestamp()
def clock(s):
 now=time.time(); assert now-START<10800,(s,now-START)
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(dict(stage=s,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),elapsed=now-START))+'\n')
def save(n,x): (P/n).write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(k,words,acts=None):
 acts=acts or k['actions']; out=[]
 for w in words:
  d=k['deck'][:]; z=[]
  for a in w:
   z.append(d[k['read'][a]]);d=[d[i] for i in acts[a]]
  out.append(z)
 return out
def inp():
 roots=[pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/tc_late_onset_20261029'),pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane4/results/tc_be3_redteam_20261029')]; expected=[('c5bde5b8b5a9ea251dc070e4fae188c20c6f6814687619406136a2f5ee653dfb','5b09b19d5a186161110146529c8820e58c90ce779bd105424292aacb67ac74a3','8613b50eaf622423e8b4d486bb46cb828900812f21557cde12a2e62e7d6673c5'),('91cafa543ec7fbb8f1025f7ee668a1e4b67761011659f64d0a109e0168133021','59ad499ffb9ff71da6b3ee976aaa4ee460b51cac244ab9b3a64a9f3be798af3b','3adbfc46d63fc3b38ce81294a38da26c093eb56ab2861fb14aa9067ce29968ce')];out=[];pins=[]
 for cohort,root,ex in zip((121,141),roots,expected):
  manifest=(root/'GENERATED_MANIFEST.json').read_bytes(); assert sha(manifest)==ex[0]; ms={pathlib.Path(a['path']).name:a for a in json.loads(manifest)['files']};arr=[]
  for name,hashv in zip(('confirm_packets.jsonl','confirm_scores.jsonl'),ex[1:]):
   raw=(root/'generated'/name).read_bytes();assert sha(raw)==hashv==ms[name]['sha256'] and len(raw)==ms[name]['bytes'];arr.append([json.loads(l) for l in raw.splitlines()]);pins.append(dict(cohort=cohort,file=name,bytes=len(raw),sha256=hashv,manifest=ex[0]))
  assert len(arr[0])==len(arr[1]);chosen=[];ct=collections.Counter()
  for x,y in zip(*arr):
   assert all(x[k]==y[k] for k in ('id','trial','book','language'))
   if x['id']=='TB3' and x['stage']=='confirm' and ct[x['language']]<2:
    ct[x['language']]+=1
    for a,b in [('key','key_hash'),('pt','source_hash')]:assert sha(json.dumps(x[a],separators=(',',':'),ensure_ascii=False).encode())==x[b]
    assert x['trial']==x['key']['trial'] and x['language']==x['book']['language'];chosen.append(x)
  assert ct=={'en':2,'fi':2};out += [(cohort,x) for x in chosen]
 save('INPUTS.json',pins);return out
def packet_file(x,letter,path):
 k=x['key'];flat=lambda xs:' '.join(map(str,xs))
 lines=[f"{len(k['read'])} {letter}",flat(k['deck']),flat(k['S']),flat(k['read'])]
 lines += [flat(a) for a in k['actions']]
 lines += [flat(itertools.chain.from_iterable(q)) for q in k['pairs']]
 lines += [str(len(w))+' '+flat(w) for w in x['pt']]
 lines += [str(len(w))+' '+flat(w) for w in x['S']]
 path.write_text('\n'.join(lines)+'\n')
def prep(packets):
 ids=[]
 for i,(co,x) in enumerate(packets):
  k=x['key'];assert k['m']==16 and 0<k['c']<1 and len(k['deck'])==83 and len(set(k['read']))==len(k['read'])
  for a,act in enumerate(k['actions']):
   p=k['S'][:];assert len(k['pairs'][a])==16
   for u,v in k['pairs'][a]:assert u!=v;p[u],p[v]=p[v],p[u]
   assert p==act and sorted(p)==list(range(83)) and all(p[r]!=k['read'][a] for r in k['read'])
  assert enc(k,x['pt'])==x['S'];counts=collections.Counter(itertools.chain.from_iterable(x['pt']));letters=sorted(counts,key=lambda a:(-counts[a],a))[:4]
  ids.append(dict(cohort=co,language=x['language'],trial=x['trial'],key_hash=x['key_hash'],source_hash=x['source_hash'],letters=letters,counts=[counts[a] for a in letters]))
  for j,a in enumerate(letters):packet_file(x,a,G/f'input_{i}_{j}.txt')
 save('SELECTED.json',ids);return ids
if __name__=='__main__':
 clock('input_start'); packets=inp();ids=prep(packets);clock('input_checkpoint')
