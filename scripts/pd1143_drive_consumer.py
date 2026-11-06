"""Unknown-key puzzle solver; receives only public design and ciphertext."""
from pd1143_drive_models import *
from pd1143_power_solver import solve_power
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--design',required=True);p.add_argument('--input',required=True);p.add_argument('--output',required=True);a=p.parse_args()
    d=next(x for x in DESIGNS if x['id']==a.design);ct=read(a.input)['ciphertext'];tick=time.monotonic();o=solve_power(d,ct,seconds=9)
    o.update(design=d['id'],seconds=time.monotonic()-tick);write(a.output,o)
