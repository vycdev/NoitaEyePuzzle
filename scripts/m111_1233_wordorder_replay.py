"""Replay the additional wordorder-source cohort after its sealed admission."""
from m111_1233_wordorder import *

def freeze():
    setup();clock('wordorder_replay_freeze');pushed('WORDORDER_FREEZE1233')
    dump('WORDORDER_REPLAY_FREEZE1233',dict(utc=utc(),code=pin(Path(__file__)),scope='Regenerate the200completed wordorder-source admission plants from their seeds, compare complete answer packets and ciphertext, independent scalar replay on first and last. No new plants or fits; no actual-input read. Run after other numerical workers stop.'))
    checkpoint('closeout freeze additional wordorder-source seed replay')

def main():
    setup();pushed('WORDORDER_REPLAY_FREEZE1233');pushed('WORDORDER_ADMISSION1233');clock('wordorder_replay');d=design()
    for j in range(200):
        p=late_source(d,1233006600000+j);tag=d['name']+'_'+str(j);a=read(G/'answers'/(tag+'.json'));ct=read(G/'inputs'/(tag+'.json'))['ct'];assert a==p and bridge_encode(d,p['sigma'],p['latent'])==ct
        if j in(0,199):assert late_replay(d,0,p['sigma'],p['plaintext'])==ct
    dump('WORDORDER_REPLAY1233',dict(utc=utc(),cases=200,characters=205400,complete_answer_and_cipher_seed_replay=True,independent_scalar_cases=2,actual_input_reads=0));checkpoint('closeout additional wordorder-source seeds replay exactly')

if __name__=='__main__':globals()[sys.argv[1]]()
