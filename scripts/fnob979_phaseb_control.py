"""Supplied full-key path through Phase B; verification, no unknown-key credit."""
from fnob979_common import *
from fnob979_native import Beam
from fnob979_controls import verify

def main():
 checkpoint('stage5_phaseB_fullkey_control_before');start=time.monotonic();beam=Beam();rows=[]
 for rule in RULES:
  for A in [27,30]:
   for pi in range(2):
    ident=f'{rule}_A{A}_{pi}';ct=read(OG/f'inputs/{ident}.json')['ciphertext'];ans=read(OG/f'answers/{ident}.json');pt=ans['source']['plaintext'];word=[x%(12 if rule=='H2'else(3 if j<3 else 4)if rule=='H3'else 13 if rule=='B3'else 16 if rule=='L1'else A)for j,x in enumerate(ans['word'])]
    # No crib letters: all1027 letters must actually pass the ordered beam.
    # A singleton allowed naming and forced canonical word provide the full key.
    allowed=[[int(p==ans['q'][c])for p in range(83)]for c in range(83)]
    z=beam.run(ct,rule,A,[[]for _ in L],allowed=allowed,width=1,cap=30,language=False,truth=pt,word=word,q=ans['q'],forceword=True)
    assert z['status']=='LEGAL'and z['stats']['truth_exit_wave']==0 and z['stats']['truth_text_exit_wave']==0 and z['exhaustive'],('FAILED_CONTROL_FULLKEY_PHASEB',ident,z['stats'])
    assert z['stats']['waves']>0 and len(z['hits'])==1 and z['hits'][0]['plaintext']==pt
    for h in z['hits']:verify(h,ct,rule,A)
    write(G/f'controls/{ident}_phaseb.json',z);rows.append(dict(plant=ident,seconds=z['seconds'],waves=z['stats']['waves'],characters=1027,exact=True,truth_path_retained=True))
  checkpoint('stage5_phaseB_fullkey_rule_checkpoint',rule=rule,cases=len(rows))
 write(R/'PHASEB_RETENTION.json',dict(label='CONTROLS_PASS',cases=rows,case_count=len(rows),characters=24*1027,binary_sha256=sha(G/'ordered.dylib'),timing='Additional post-pilot closeout verification. Pre-pilot full-text crib controls cover Phase A; this complementary supplied-full-key control uses zero crib and exercises every Phase B letter. No frozen source/model/binary or pilot selection changes.',information='Entire true naming supplied as singleton allowed-site matrix and canonical true word forced. This is full-key legality/path retention only, never unknown-key recovery or owner-gate credit.'))
 charge('phaseB_fullkey_verification',time.monotonic()-start);checkpoint('stage5_phaseB_fullkey_control_checkpoint',cases=len(rows))
if __name__=='__main__':main()
