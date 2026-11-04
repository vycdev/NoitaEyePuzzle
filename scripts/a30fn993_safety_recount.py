"""Post-run exact recount of the optional action-safety receipt's full scope.

No puzzle message is loaded and no solver setting or gate result is changed.
"""
from a30fn993_common import *
from a30fn993_models import readers,pull,ORDER
def main():
    bank=set(readers(30));rows=[]
    for model in ORDER:
        if model=='CL':
            actions=(pull(model,tuple([v]*4),a) for a in range(30) for v in range(30))
            provenance='CL equation factors over a and w[a%4], all 900 combinations'
        else:
            p=G/'tables'/(model+'.actions');buf=p.read_bytes()
            row=next(r for r in read(R/'BUILD993.json')['tables'] if r['model']==model)
            assert sha(p)==row['sha256'] and len(buf)%83==0
            actions=(buf[i:i+83] for i in range(0,len(buf),83));provenance=sha(p)
        count=0
        for P in actions:
            assert sorted(P)==list(range(83))
            assert bank.isdisjoint(P[p] for p in bank)
            count+=1
        rows.append(dict(model=model,actions=count,reader_input_tests=count*30,all_reader_images_outside_bank=True,provenance=provenance))
    write(R/'ACTION_SAFETY_RECOUNT993.json',dict(status='PASS',rows=rows,scope_correction='The optional earlier ACTION_ALGEBRA_AUDIT993 sampled P[C_a] for its current letter. That test alone is insufficient to prove the all-next-letter no-repeat claim. This post-run recount checks P[C_b] outside the entire reader bank for every next letter b and every action. It supplies no additional recovery or gate credit.',proof='With old deck D and emitted face D[C_a], the next deck is Dnew[p]=D[P[p]]. Immediate repetition at any reader C_b would require P[C_b]=C_a. The audited disjoint reader images rule this out, independently of the free naming.',settings_changed=False,eye_values_read=False))
    print(canon(rows))
if __name__=='__main__':main()
