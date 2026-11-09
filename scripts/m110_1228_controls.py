"""Meaningful supplied-key, illegal-site and legal-contrast puzzle controls."""
from m110_1228_solver import *
def controls(d,seed=1228660000):
    rows=[]
    for j in range(4):
        lang=('EN','FI')[j%2];pt,prov=legal_source(d,lang,seed+j,role='contrast');k,sig=draw(seed+100+j,d);ct=encode(d,k,sig,pt)
        got=solve(d,ct,60,known_key=k,known_sigma=sig)
        assert got['status']=='SAT' and got['plaintext']==pt and got['reencrypts'],(d['name'],j,got)
        rows.append(dict(case=j,language=lang,status='SAT',correct=1027,total=1027,seconds=got['seconds'],source=prov))
        if j==0:
            # Site81 can never equal3*a+q for0<=a<=26,0<=q<=2.
            bad=[r[:] for r in ct];b,t=0,0;bad[b][t]=sig[atlas(d['atlas_index'],k,phase(d,b,t))[81]]
            fault=solve(d,bad,60,known_key=k,known_sigma=sig)
            assert fault['status']=='UNSAT',fault
    return dict(status='PASS',design=d['name'],supplied_key_characters=4108,legal_EN=2,legal_FI=2,rows=rows,
                fault=dict(status='UNSAT',seconds=fault['seconds'],cell=[0,0],proof='With supplied naming/key the changed glyph has stencil slot81;3*a+q<=80 for every legal source/state.'),
                scope='Complete physical/source controls, not unknown-key recovery or owner-gate credit.')
if __name__=='__main__':
    setup();d=next(x for x in designs() if x['name']==sys.argv[1]);out=controls(d);dump('CONTROLS1228_'+d['name'],out)
