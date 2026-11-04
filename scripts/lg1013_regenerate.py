import sys;sys.dont_write_bytecode=True
"""Rebuild frozen pilot inputs in a new ignored directory, without solver calls."""
from lg1013_common import *
import urllib.request,unicodedata,shutil
PH=load_module(ROOT/'scripts/fn1004_physical.py','physical_regenerate')
def checkpoint(stage,**kw):
 if '--offline' in sys.argv:print(canon(dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),offline_replay=True,**kw)),flush=True)
 else:clock(stage,**kw)

def main():
 checkpoint('stage6_regeneration_begin');out=G/('regeneration_'+datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S'));assert not out.exists();(out/'books').mkdir(parents=True);rows=[]
 src=load_module(ROOT/'scripts/lg1013_sourceplant.py','source_regenerate');src.G=out
 seal=read(R/'PILOT_INPUT_SEAL1013.json')['jobs']
 for i,b in enumerate(read(R/'SOURCES1013.json')['chosen']):
  A=b['A'];book=b['book'];raw=G/f'books/pg{book}.txt'
  data=raw.read_bytes()if raw.exists()else urllib.request.urlopen(b['url'],timeout=30).read();assert hashlib.sha256(data).hexdigest()==b['raw_sha256'];(out/f'books/pg{book}.txt').write_bytes(data)
  text=data.decode('utf-8-sig');start=re.search(r'\*\*\* START OF .*?\*\*\*',text);end=re.search(r'\*\*\* END OF .*?\*\*\*',text);assert start and end
  body=unicodedata.normalize('NFC',text[start.end():end.start()].lower());norm=''.join(c for c in body if c in ALPH[A]);assert hashlib.sha256(norm.encode()).hexdigest()==b['normalized_sha256'];(out/f'books/A{A}_{book}.txt').write_text(norm)
  source=src.packet(f'A{A}',book,1013021000+i);assert src.provenance(source)==1027
  rng=random.Random(1013022000+i);q=list(range(83));rng.shuffle(q);w=[rng.randrange(A),rng.randrange(A),0,0];ct=PH.encrypt('M61_A4',w,q,source['plaintext'],A);crib=[p[:n]for p,n in zip(source['plaintext'],OPEN)]
  p=dict(ct=ct,cr=crib,a=A,n=83,domains=[[v]for v in w],q=[-1]*83,cap=300,limit=10000,en=0,variant=0,seed=1013010000,profile=0);packet=out/f'pilot_packet{i}.json';write(packet,p);assert sha(packet)==seal[i]['sha256']
  ans=dict(source=source,text=source['plaintext'],q=q,keyword=w,A=A);answer=out/f'pilot_answer{i}.json';write(answer,ans)
  oldanswer=G/f'answers/pilot{i}.json';same=sha(answer)==sha(oldanswer)if oldanswer.exists()else None;assert same is not False
  rows.append(dict(plant=i,A=A,book=book,packet_sha256=sha(packet),expected_packet_sha256=seal[i]['sha256'],same_complete_input=True,same_answer_if_cache_present=same))
 write((out/'REGENERATION_REPLAY1013.json'if '--offline'in sys.argv else R/'REGENERATION1013.json'),dict(status='PASS',directory=str(out),rows=rows,solver_calls=0,model_regeneration='lg1013_models.py reconstructs5gram probabilities and verifies exact977order4 bytes; requires pinned977 normalized training caches in lane1. Public source IDs and normalized hashes are in MODELS1013.json.'))
 checkpoint('stage6_regeneration_complete',packets=4)
if __name__=='__main__':main()
