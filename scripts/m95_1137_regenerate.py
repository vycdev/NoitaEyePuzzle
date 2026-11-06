"""Synthetic-only replay entry point. Never imports or runs the Eye census."""
import argparse
from m95_1137_finish import synthetic_replays,G,ROOT,read,write,R,pin
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',default='generated/m95_1137/regeneration');args=ap.parse_args()
    path=(ROOT/args.output).resolve();assert path.is_relative_to(G),'Owned generated path only'
    a,b=synthetic_replays(path,include_core=False)
    assert a['replay_cases']==read(R/'SEED_REPLAY1137.json')['replay_cases']
    old=read(R/'REENCRYPTION1137.json')
    assert b['consumer_keys']==old['consumer_keys'] and b['consumer_characters']==old['consumer_characters'] and b['calls']==old['calls']
    print('PASS: synthetic seed replay and all returned-key forward checks; no Eye import or census.')
if __name__=='__main__':main()
