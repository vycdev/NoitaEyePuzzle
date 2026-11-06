"""Runnable synthetic-only entry point for every Marathon94 decode consumer.

Example: python scripts/m94_1131_decode.py --model MATCH_TC --seed 1131 --reduced
Eye access is confined to the already-frozen stage4 script and gated stage5.
"""
from m94_1131_round2_models import *
from m94_1131_engine import *
from m94_1131_round2 import literal2
import argparse

def run(model,seed,reduced=False):
 n,A,lengths=(5,2,[7,8]) if reduced else (83,27,L);rng=random.Random(seed);key=[rng.randrange(4),rng.randrange(1,n),rng.randrange(n)];pt=[[rng.randrange(A) for _ in range(l)] for l in lengths];ct=encode(model,key,pt,n,A);assert literal2(model,key,pt,n,A)==ct
 rec,solutions=census(model,ct,f'cli_{model}_{seed}',n,A,49,30);true=any(w['key']==key and w['plaintext']==pt for w in solutions);assert rec['status']!='COMPLETE' or true
 assert all(literal2(model,w['key'],w['plaintext'],n,A)==ct for w in solutions)
 return dict(model=model,seed=seed,reduced=reduced,call=rec,true_key_kept=true,independent_reencrypt=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--model',choices=MODELS+ROUND2,required=True);p.add_argument('--seed',type=int,required=True);p.add_argument('--reduced',action='store_true');a=p.parse_args();print(json.dumps(run(a.model,a.seed,a.reduced),sort_keys=True))
