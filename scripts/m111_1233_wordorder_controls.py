"""Known-key engineering for the source-order decoder; zero recovery credit."""
from m111_1233_wordorder_native import *
from m111_1233_wordorder import design

def main():
    setup();clock('wordorder_engineering');compile_engine();d=design()
    dump('WORDORDER_ENGINEERING_FREEZE1233',dict(utc=utc(),model=d,binary=pin(G/'wordorder_solver'),code=[pin(Path(__file__)),pin(ROOT/'scripts/m111_1233_wordorder_native.py'),pin(ROOT/'scripts/m111_1233_wordorder_solver.cpp')],controls='Existing revealed admission cases0and1, supplied full naming, full unknown inner source order; one-glyph faults. No fresh plants, no gate credit, no actual input.'))
    checkpoint('stage5 source-order engine engineering freeze');pushed('WORDORDER_ENGINEERING_FREEZE1233');rows=[]
    for j in range(2):
        tag=d['name']+'_'+str(j);a=read(G/'answers'/(tag+'.json'));ct=read(G/'inputs'/(tag+'.json'))['ct'];bad=[r.copy()for r in ct];bad[0][0]=(bad[0][0]+1)%83
        good,fault=batch([dict(model=d,ct=ct,label='wordorder_known_'+str(j),sigma=a['sigma']),dict(model=d,ct=bad,label='wordorder_fault_'+str(j),sigma=a['sigma'])],30)
        assert good['status']=='SAT'and good['plaintext']==a['plaintext']and fault['status']=='UNSAT'
        rows.append(dict(case=j,correct=1027,exact_reencryption=True,fault='UNSAT'))
    dump('WORDORDER_ENGINEERING1233',dict(utc=utc(),rows=rows,characters=2054,owner_gate_credit=0));checkpoint('stage5 source-order engine known-key controls pass')

if __name__=='__main__':main()
