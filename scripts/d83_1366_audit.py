"""Timed independent endpoint certifier; reports projections separately."""
from d83_1366_common import *
def audit(tag,case,answer=None):
    background();p=read(G/f'inputs/{case}.json');o=read(G/f'outputs/{tag}.json')
    row=dict(tag=tag,case=case,output=pin(G/f'outputs/{tag}.json'),**decision(p,o),seconds=o['seconds'],proposals=o['proposals'],reader_hits=o['reader_hits'],crib_hits=o['crib_hits'])
    if answer:row.update(grade(p,read(G/f'answers/{answer}.json'),o))
    row['unknown_correct']=row['correct']-sum(x is not None for cr in p['crib'] for x in cr) if answer else None
    row['unknown_characters']=sum(x is None for cr in p['crib'] for x in cr)
    row['readable_physical_output']=row['accepted']
    # Preserve text for local review; only compact scores enter tracked receipts.
    (G/f'outputs/{tag}.txt').write_text('\n'.join(''.join('abcdefghijklmnopqrstuvwxyz '[x] for x in rr) for rr in o['plaintext'])+'\n')
    dump('ENDPOINT_'+tag,row)
if __name__=='__main__':audit(*sys.argv[1:])
