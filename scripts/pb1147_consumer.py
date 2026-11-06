"""Standalone puzzle solver: public host/rung and ciphertext only."""
from pb1147_model import *
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--host',required=True);p.add_argument('--rung',required=True);p.add_argument('--input',required=True);p.add_argument('--output',required=True);p.add_argument('--seconds',type=float,default=60);a=p.parse_args();d=next(x for x in DESIGNS if x['id']==a.host);ct=read(a.input)['ciphertext'];write(a.output,solve(d,a.rung,ct,seconds=a.seconds))
