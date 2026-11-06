"""Synthetic-only compact receipt replay; never imports Eye data or invokes Git."""
import argparse
from m93_1126_controls import *
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--synthetic',action='store_true',required=True);ap.parse_args();dest=G/'regeneration';dest.mkdir(exist_ok=True);rows=[]
 for r in read(R/'CONSUMER_CONTROLS1126.json')['full']:
  m=r['model'];i=MODELS.index(m);rng=random.Random(1126110000+i);key=[rng.randrange(4),rng.randrange(1,83),rng.randrange(83)];pt=[[rng.randrange(27)for _ in range(l)]for l in L];ct=literal_encode(m,key,pt);old=read(ROOT/r['artifact']['path']);assert key==old['key']and pt==old['plaintext']and ct==old['ciphertext']
  p=dest/f'{m}.json';write(p,dict(model=m,key=key,plaintext=pt,ciphertext=ct));rows.append(pin(p))
 write(dest/'REPLAY.json',dict(status='PASS',full_uniform_seed_replays=12,outputs=rows,Eye_access=False,git_invocations=0))
 print('PASS:12syntheticfull-packetseedreplays;noEyeorGitaccess')
if __name__=='__main__':main()
