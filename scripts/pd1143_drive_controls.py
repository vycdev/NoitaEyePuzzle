"""Complete reduced key/source-set checks, including active feedback clocks."""
from pd1143_drive_models import *
from pd1143_power_solver import solve_power as solve

def enumerate_keys(d,ct,n,A):
    kept=[]
    for k in itertools.product(range(n),repeat=d['period']):
        possible=True
        for b,row in enumerate(ct):
            if not any(literal(d,k,[[] for _ in range(b)]+[word],n,A)[b]==row for word in itertools.product(range(A),repeat=len(row))):possible=False;break
        if possible:kept.append(list(k))
    return kept

def run():
    clock('stage3_drive_controls_before');selected=read(R/'KILL_TABLE_AUTO_DRIVE1143.json')['selected'] if (R/'KILL_TABLE_AUTO_DRIVE1143.json').exists() else [d['id'] for d in DESIGNS];rows=[]
    for d in [x for x in DESIGNS if x['id'] in selected]:
        cases=[]
        for i in range(12):
            n=5 if i%2==0 else 7;A=2;small=d|dict(period=2,opening=2);rr=random.Random(1143270000+100*d['index']+i)
            pt=[[rr.randrange(A) for _ in range(3+i%3)] for b in range(2)];key=[rr.randrange(n) for _ in range(2)];ct=literal(small,key,pt,n,A);assert encode(small,key,pt,n,A)==ct
            if i%3==2:ct[1][-1]=rr.randrange(n)
            expected=enumerate_keys(small,ct,n,A);o=solve(small,ct,n,A,all_keys=True)
            actual=[] if o['status']=='UNSAT' else o['keys'];assert actual==expected,(d['id'],i,expected,actual)
            if 'enumeration_complete' in o:assert o['enumeration_complete']
            cases.append(dict(case=i,n=n,A=A,opening=2,period=2,body_lengths=list(map(len,pt)),accepted_keys=len(expected),all_key_source_sets_equal=True,post_opening_feedback_exercised=True))
        small=d|dict(period=2,opening=2);n=5;A=2;B=bank(d['bank_recipe'],n,A);diff={(x-y)%n for x in B for y in B};missing=next(x for x in range(n) if x not in diff)
        faults=[([[0,0,missing]],dict(kind='MISSING_BANK_DIFFERENCE',bank=list(B),missing=missing,proof='Opening0 and first post-opening2 share dial0, whose two images cannot differ by this absent bank difference.')),
                ([[0],[1],[2]],dict(kind='RESET_PIGEONHOLE',proof='Three distinct resetclock0 glyphs cannot fit the2source images of one dial.'))]
        for ct,proof in faults:assert solve(small,ct,n,A)['status']=='UNSAT' and enumerate_keys(small,ct,n,A)==[]
        rows.append(dict(design=d['id'],reduced=cases,proved_faults=[p for c,p in faults]))
        print('DRIVE_CONTROLS',d['id'],'PASS',flush=True)
    write(R/'CONTROLS_DRIVE1143.json',dict(status='PASS',designs=len(rows),reduced_packets=12*len(rows),independently_proved_faults=2*len(rows),rows=rows,independence='Independent literal wheel and separately coded clock; exhaustive all keys and all source words. Optional reduced opening2 exercises feedback, full model remains opening49.'))
    clock('stage3_drive_controls_complete',designs=len(rows))
    checkpoint('stage3 twelve exhaustive active-feedback packets and two proved faults per selected design')
if __name__=='__main__':run()
