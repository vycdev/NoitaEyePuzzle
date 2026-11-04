"""Three distinct declared framing faults per open role, after alias review."""
from fs1020_common import *
from fs1020_roles import decode
from fs1020_search import call

def main():
    rows=[]
    for role in ['KEY','CT']:
        w=next(p for p in read(G/'geometry_witnesses.json')if p['role']==role);A=w['A']
        for name in ['wrong_role','off_by_one_c0','c0_dropped']:
            queried_role=('CT'if role=='KEY'else'KEY')if name=='wrong_role'else'BASE'if name=='c0_dropped'else role
            c0=[(v+1)%83 for v in C0]if name=='off_by_one_c0'else C0
            got=decode(queried_role,w['w'],w['q'],w['ciphertext'],c0,A)
            caught=got is None or not got['full']or got['text']!=w['text']
            assert caught,(role,name)
            summary,hits=call('FAULT_'+role+'_'+name,A,w['ciphertext'],w['text'],c0,queried_role,kind='baseline'if name=='c0_dropped'else'tolerant',e=0,orth=False,cap=5,limit=1,domains=[[v]for v in w['w']],fixed=w['q'])
            assert summary['status']=='EMPTY'and not hits,(role,name,summary)
            rows.append(dict(role=role,fault=name,queried_role=queried_role,c0_sha256=digest(c0),caught=True,full_legal_text=bool(got and got['full']),native_summary=summary))
    write(R/'FAULT_SUPPLEMENT1020.json',dict(status='PASS',faults=rows,caught=6,per_role=3,qualification='The initial wrong-role probe selected BASE, aliasing the separate c0-dropped probe. Original CONTROLS remains preserved. These replacement wrong-role probes swap KEY and CT; omission remains BASE; off-by-one changes metadata only. No consumer, pilot setting, source draw, output selection or recovery grade changed.'))
    checkpoint('distinct_fault_supplement_checkpoint',faults=6)
if __name__=='__main__':main()
