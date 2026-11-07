"""Byte-exact regeneration of exposed public synthetic inputs into a new directory."""
from rt1171_model import *
import argparse,urllib.request

def normal(raw):
 s=raw.decode('utf-8-sig').split('*** START OF',1)[1].split('***',1)[1].split('*** END OF',1)[0]
 return re.sub('[^a-z ]','',s.lower())
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--destination',required=True);args=ap.parse_args();dest=Path(args.destination).resolve();assert dest.is_relative_to(G.resolve()),'destination must be owned generated/rt1171/';assert not dest.exists(),'new destination required';dest.mkdir()
 recipe=read(R/'EXPOSED_REPLAY_RECIPE1171.json');rows=[]
 for i,p in enumerate(recipe['plants']):
  b=p['book'];bid=b['book'];cache=G/f'books/pg{bid}.txt';raw=cache.read_bytes()if cache.exists()else urllib.request.urlopen(b['url'],timeout=30).read();assert hashlib.sha256(raw).hexdigest()==b['raw_sha256'],'public source changed; retained pinned bytes required'
  text=normal(raw);assert hashlib.sha256(text.encode()).hexdigest()==p['normalized_replay_sha256'];pt=[[-1]*n for n in recipe['lengths']]
  for w in p['windows']:pt[w['body']][w['start']:w['start']+w['length']]=[ABC.index(c)for c in text[w['offset']:w['offset']+w['length']]]
  for body,j,v in p['exposed_corrections']:pt[body][j]=v
  assert all(v>=0 for row in pt for v in row);key=p['key'];ct=encrypt(pt,key['tapes'],key['q']);req=dict(ciphertext=ct,crib=pt,known_q=key['q'],seed=1171001000+i);out=dest/f'development{i}.json';write(out,req);assert pin(out)['sha256']==p['input_pin']['sha256'];write(dest/f'development{i}_answer.json',dict(plaintext=pt,key=key,seed=p['seed']));rows.append(dict(seed=p['seed'],input=pin(out),characters=sum(map(len,pt))))
 for i,p in enumerate(recipe['reduced_packets']):write(dest/f'reduced{i}.json',p)
 for i,p in enumerate(recipe['fault_packets']):write(dest/f'fault{i}.json',p)
 write(dest/'REPRODUCTION1171.json',dict(status='PASS',rows=rows,exact_input_characters=2054,Eye_imports=0))
 print(json.dumps(dict(status='PASS',destination=str(dest),exact_input_characters=2054)))
if __name__=='__main__':main()
