"""Whole-message supplied-key controls for all three role-aware consumers."""
from fs1020_common import *
from fs1020_search import call
from fs1020_pilot import summarize,grade

def main():
    checkpoint('stage2_supplied_key_controls_before');assert (R/'PILOT_OUTPUT_SEAL1020.json').exists();rows=[]
    for item in read(R/'PILOT_INPUT_SEAL1020.json')['plants']:
        p=read(G/'packets'/(item['tag']+'.json'));truth=read(G/'answers'/(item['tag']+'.json'))
        for kind,arm,label in [('tolerant',0,'A4'),('language',1,'LDS'),('language',2,'ANNEAL')]:
            cr=p['crib']if kind=='tolerant'else p['exact_crib151']
            s,hs=call('FULL_'+label+'_'+item['tag'],p['A'],p['ciphertext'],cr,C0,p['role'],kind=kind,e=1 if kind=='tolerant'else 0,orth=kind=='tolerant',cap=10,limit=1,arm=arm,domains=[[v]for v in truth['w']],fixed=truth['q'])
            selected=summarize(hs,p,kind);assert len(selected)==1
            g=grade(selected[0],truth);assert g['passes']and g['exact'],(item['tag'],label,g)
            rows.append(dict(tag=item['tag'],consumer=label,summary=s,exact_physical_reencryption=True,characters=g['total']))
    write(R/'FULL_KEY_CONTROLS1020.json',dict(status='PASS',rows=rows,recovery_credit=0,scope='Same pilot packets after their primary outputs were sealed; complete key and true keyword supplied. Tests adapter/reset/physical replay, not unknown-key power.'))
    checkpoint('stage2_supplied_key_controls_checkpoint',controls=len(rows))
if __name__=='__main__':main()
