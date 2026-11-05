"""Replay fresh synthetic input/answer packets only, never an Eye census."""
from m84_1073_sources import *
from m84_1073_nulls import make_null
def main():
 import argparse
 p=argparse.ArgumentParser();p.add_argument('--output',required=True);args=p.parse_args();dest=(ROOT/args.output).resolve();assert dest.is_relative_to(G)and not dest.exists();dest.mkdir(parents=True)
 clock('stage4_synthetic_seed_replay_before');rows=[]
 for phase in ['pilot','gate']:
  seal=read(R/f'{phase.upper()}_INPUT_SEAL1073.json');base=1073200000 if phase=='pilot'else 1073300000
  for e in seal['entries']:
   model=e['model'];m=MODELS.index(model);i=e['case'];u,v=sizes(model);rng=random.Random(base+10000+100*m+i);key=[rng.randrange(u),rng.randrange(v),rng.randrange(83)]
   pt,ct,source,facts=makeplant(model,key,e['book'],base+100*m+i);child,cert=make_null(ct,base+20000+100*m+i)
   objects={'input':dict(ciphertext=ct),'answer':dict(plaintext=pt,key=key,source=source),'null':dict(ciphertext=child)}
   for kind,obj in objects.items():
    op=dest/f'{phase}_{model}_{i}_{kind}.json';write(op,obj);assert sha(op)==e[kind]['sha256'],(phase,model,i,kind);rows.append(dict(path=str(op.relative_to(ROOT)),sha256=sha(op),expected=e[kind]['sha256']))
   assert facts==e['facts'];clock('stage4_synthetic_seed_replay_checkpoint',phase=phase,model=model,case=i,files=len(rows))
 write(R/'SEED_REPLAY1073.json',dict(status='PASS',files=rows,plants=len(rows)//3,eye_calls=0,output_root=str(dest.relative_to(ROOT))))
 clock('stage4_synthetic_seed_replay_complete',files=len(rows))
if __name__=='__main__':main()
