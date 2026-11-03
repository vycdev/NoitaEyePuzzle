"""Final native rejection audit; no recovery tuning or pilot regrading."""
from sact970_source import *
import copy

def main():
    boundary('stage6_native_fault_audit_start')
    packet=read(G/'inputs'/'C2_TIED_ONE.json');answer=read(G/'answers'/'C2_TIED_ONE.json')
    pt=answer['source']['pt'];key=answer['key'];cases=[]
    altered=copy.deepcopy(packet);altered['cipher'][0][50]=(altered['cipher'][0][50]+1)%83
    cases.append(('F_GLYPH',altered,key,'One glyph disagrees with the supplied complete key.'))
    changed=copy.deepcopy(key);row=changed['swaps'][0]
    X=sorted(changed['read'])[:14];used=set(sum(row[:3],[]));row[0][0]=next(p for p in X if p not in used)
    legal(changed)
    altered=copy.deepcopy(packet);altered['cipher']=encrypt(changed,pt);geometry(altered,pt)
    cases.append(('F_FAMILY',altered,changed,'Legal I_ARC text/key pair, but one letter action violates TIED_ONE.'))
    changed=copy.deepcopy(key);rr=sorted(changed['read']);p=rr[0]
    nextp=rr[1];changed['read'][changed['read'].index(nextp)]=p+1
    cases.append(('F_BANK',packet,changed,'The supplied read bank has an adjacent pair.'))
    rows=[]
    for i,(tag,p,k,reason) in enumerate(cases):
        inp=G/'inputs'/f'{tag}.txt';native_input(inp,p,pt,0,10,970901000+i,k)
        result=run_native(tag,inp,10)
        assert result['status']=='UNSAT' and not result.get('key'),(tag,result)
        rows.append(dict(tag=tag,status=result['status'],seconds=result['seconds'],reason=reason,
                         output=pin(G/'outputs'/f'{tag}.json'),seal=pin(G/'outputs'/f'{tag}.SEAL.json')))
    write(D/'NATIVE_FAULT_REJECTIONS.json',dict(label='FAULTS_CAUGHT',faults=3,rows=rows,
      role='Additional closing audit; the frozen model, solver, pilot inputs, budgets and grades are unchanged.'))
    boundary('stage6_native_fault_audit_complete');print('Three native faults rejected',flush=True)

if __name__=='__main__':main()
