"""One serial read-only consumer worker for a frozen disjoint widening part."""
from cy1135_parallel import *
def main():
 part=int(sys.argv[1]);assert part in [0,1];assert (R/'WIDENING_FREEZE1135.json').exists();attach();screen.checkpoint=lambda label:print('Coordinatorwillcheckpointbothdisjointparts:',label,flush=True);rows=read(G/f'widen_part_{part}.json');screen.run(f'WIDEN_{part}',rows)
if __name__=='__main__':main()
