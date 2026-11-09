"""Replay the additional canonical-source cohort after its sealed admission."""
from m111_1233_canonical import *

def freeze():
    setup();clock('canonical_replay_freeze');pushed('CANONICAL_FREEZE1233')
    dump('CANONICAL_REPLAY_FREEZE1233',dict(utc=utc(),code=pin(Path(__file__)),scope='Regenerate the200completed canonical-source admission plants from their seeds, compare complete answer packets and ciphertext, independent scalar replay on first and last. No new plants or fits; no actual-input read. Run after other numerical workers stop.'))
    checkpoint('closeout freeze additional canonical-source seed replay')

def main():
    setup();pushed('CANONICAL_REPLAY_FREEZE1233');pushed('CANONICAL_ADMISSION1233');clock('canonical_replay');d=design()
    for j in range(200):
        p=late_source(d,1233006100000+j);tag=d['name']+'_'+str(j);a=read(G/'answers'/(tag+'.json'));ct=read(G/'inputs'/(tag+'.json'))['ct'];assert a==p and bridge_encode(d,p['sigma'],p['latent'])==ct
        if j in(0,199):assert late_replay(d,0,p['sigma'],p['plaintext'])==ct
    dump('CANONICAL_REPLAY1233',dict(utc=utc(),cases=200,characters=205400,complete_answer_and_cipher_seed_replay=True,independent_scalar_cases=2,actual_input_reads=0));checkpoint('closeout additional canonical-source seeds replay exactly')

if __name__=='__main__':globals()[sys.argv[1]]()
