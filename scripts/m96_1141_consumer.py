"""Standalone exact phase-palette solver: input packet/public model only."""
from m96_1141_models import *
def main():
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--input',required=True);p.add_argument('--output',required=True);p.add_argument('--design',required=True);a=p.parse_args()
    d=next(x for x in DESIGNS if x['id']==a.design);ct=read(a.input)['ciphertext'];tick=time.monotonic();out=solve(d,ct);out.update(design=d['id'],seconds=time.monotonic()-tick,complete=True,selection='Lexicographically smallest complete mechanical key; no language ranking or pruning.')
    write(a.output,out)
if __name__=='__main__':main()
