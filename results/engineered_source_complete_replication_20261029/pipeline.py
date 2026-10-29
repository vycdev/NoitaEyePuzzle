"""Step 247 synthetic pilot/main generator and validator; one process only."""
import argparse,hashlib,itertools,json,pathlib,time,sys
from core import keys,shuffle,source,encode,decode,events,independent,digest,lcp,legal
from detector import detect
from score import score,FLOORS
from validate import physical,checks,independent_structure
from finalizer import append,seal,dumps
R=pathlib.Path(__file__).parent
LIB=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/tc_late_onset_20261029/generated/confirm_packets.jsonl')
SHA='5b09b19d5a186161110146529c8820e58c90ce779bd105424292aacb67ac74a3'
LAWS=('single_fork','two_four_substitutions')

def selection(stage):
 d=json.loads((R/'SELECTION.json').read_text());part=slice(0,4) if stage=='pilot' else slice(4,20)
 return [dict(entry,language=lang) for z in zip(d['en'][part],d['fi'][part]) for entry,lang in zip(z,('en','fi'))]

def library(stage):
 assert hashlib.sha256(LIB.read_bytes()).hexdigest()==SHA
 wanted={x['trial']:x for x in selection(stage)};found={}
 for line in LIB.open():
  q=json.loads(line)
  if q['id']=='TB3' and not q.get('control',False) and q['trial'] in wanted:
   assert digest(q['pt'])==q['source_hash']==wanted[q['trial']]['source_hash'];found[q['trial']]=q
 assert set(found)==set(wanted)
 return found

def uid(stage,i,law,arm,control):return f'{stage}|{i:02}|{law}|{arm}|{control}'
def expected(stage):
 return [uid(stage,i,law,arm,control) for i in range(len(selection(stage))) for law in LAWS for arm in ('Q4','TB3') for control in ('original','joint')]

def metrics(S,H):
 z=score(S,H);z.update(opportunities=0,mask_opportunities=0,eligible_pairs=0,d24_pairs=0,d24_run13=False,d24_mask=False)
 for i,j in itertools.combinations(range(9),2):
  x,y=S[i],S[j];d,r,m=events(x,y);n=min(len(x),len(y))
  if 0<d<n:
   z['eligible_pairs']+=1;z['opportunities']+=min(64,n-d-1);z['mask_opportunities']+=d+25<=n
   if d==24:
    z['d24_pairs']+=1;z['d24_run13']|=any(b-a>=13 for a,b in r);z['d24_mask']|=m
 d,r,m=events(S[0],S[1]);z.update(E1W1_d=d,E1W1_run13=any(e-s>=13 for s,e in r),E1W1_mask=m,E1W1_opportunities=min(64,min(len(S[0]),len(S[1]))-d-1) if 0<d<min(len(S[0]),len(S[1])) else 0)
 return z

def group(stage,i,entry,q):
 tag=f'{stage}:{i:02d}';A=27 if entry['language']=='en' else 30
 tb,q4=keys(tag,A)
 for law in LAWS:
  pt=source(q,law)
  for k in (q4,tb):
   for control in ('original','joint'):
    kk=k if control=='original' else shuffle(k,tag)
    S=[encode(kk,w) for w in pt];H=detect(S);values=metrics(S,H)
    yield dict(uid=uid(stage,i,law,k['id'],control),stage=stage,group=i,language=entry['language'],source_trial=entry['trial'],source_hash=entry['source_hash'],law=law,arm=k['id'],control=control,key=kk,pt=pt,S=S,H=H,values=values)

def run(stage,dest):
 if stage=='main':
  frozen=json.loads((R/'FROZEN.json').read_text());assert frozen['status']=='FROZEN'
  for x in frozen['files']:
   assert hashlib.sha256((R/x['name']).read_bytes()).hexdigest()==x['sha256'],x['name']
 dest.mkdir(parents=True,exist_ok=True);path=dest/f'{stage}.jsonl';lib=library(stage);start=time.monotonic()
 with path.open('x') as f:
  for i,e in enumerate(selection(stage)):
   for p in group(stage,i,e,lib[e['trial']]):append(f,p)
   f.flush();print(stage,'group',i+1,'/',len(selection(stage)),'elapsed',round(time.monotonic()-start,2),flush=True)
 receipt=seal(path,expected(stage));receipt['seconds']=time.monotonic()-start
 (dest/f'{stage}_writer.json').write_text(json.dumps(receipt,indent=2)+'\n')
 return receipt

def read_rows(path):
 with path.open() as f:
  for line in f:yield json.loads(line)['payload']

def audit(stage,dest,independent_all=False):
 path=dest/f'{stage}.jsonl';receipt=seal(path,expected(stage));lib=library(stage);counts=0;chars=0;checksums=[];start=time.monotonic()
 for p in read_rows(path):
  q=lib[p['source_trial']];assert p['pt']==source(q,p['law']);physical(p['key'],p['pt'],p['S']);checks(p['S'],p['H']);assert metrics(p['S'],p['H'])==p['values']
  if independent_all or p['group']<8:
   a=independent_structure(p['S'],p['H']);v=p['values'];assert all(v[n]==x for n,x in a.items()),(p['uid'],a,v)
  counts+=1;chars+=sum(map(len,p['pt']));checksums.append(digest(p))
  if counts%8==0:print('audit',stage,counts,'elapsed',round(time.monotonic()-start,2),flush=True)
 receipt.update(physical_packets=counts,physical_characters=chars,independent_run_mask_passages_offsets=counts,independent_six_packets=counts if independent_all else min(64,counts),seconds=time.monotonic()-start,record_digest=digest(checksums))
 (dest/f'{stage}_audit.json').write_text(json.dumps(receipt,indent=2)+'\n');return receipt

def replay(stage,dest,n):
 lib=library(stage);saved={p['uid']:digest(p) for p in read_rows(dest/f'{stage}.jsonl') if p['group']<n};new={}
 for i,e in enumerate(selection(stage)[:n]):
  for p in group(stage,i,e,lib[e['trial']]):new[p['uid']]=digest(p)
 assert saved==new
 (dest/f'{stage}_replay.json').write_text(json.dumps(dict(groups=n,packets=len(saved),sha256=digest(new)),indent=2)+'\n')

def main():
 ap=argparse.ArgumentParser();ap.add_argument('action',choices=['run','audit','replay']);ap.add_argument('stage',choices=['pilot','main']);ap.add_argument('--dest',default=str(R/'generated'));args=ap.parse_args();dest=pathlib.Path(args.dest)
 if args.action=='run':run(args.stage,dest)
 elif args.action=='audit':audit(args.stage,dest,args.stage=='pilot')
 else:replay(args.stage,dest,min(8,len(selection(args.stage))))
if __name__=='__main__':main()
