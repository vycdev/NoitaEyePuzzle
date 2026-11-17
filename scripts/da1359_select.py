"""Cross-restart disagreement in fixed reader/origin coordinates, input only."""
def disagreement(key, others):
    assert others
    n=len(key['q']); a=len(key['T']); k=len(others)
    # q[r] names the card at initial physical origin r. T[x][r] is a pull
    # source at physical destination r; never compare inverse naming slots.
    return ([sum(key['T'][x] != z['T'][x] for z in others)/k for x in range(a)],
            [sum(key['q'][r] != z['q'][r] for z in others)/k for r in range(n)])

def selectors(key, others, cf_rows, cf_names):
    dr,dn=disagreement(key,others)
    rr=sorted(range(1,len(dr)),key=lambda x:(-dr[x],-cf_rows[x],x))
    nr=sorted(range(len(dn)),key=lambda r:(-dn[r],-cf_names[r],r))
    allr=[x for x in rr if dr[x]>0]; alln=[r for r in nr if dn[r]>0]
    def cut(rows,names,rb,nb):return dict(B=sorted(rows[:rb]),N=sorted(names[:nb]))
    return dict(row_disagreement=dr,name_disagreement=dn,row_rank=rr,name_rank=nr,
                blocks={'D-RANK':cut(rr,nr,16,13),
                        'D-ALL':dict(B=sorted(allr),N=sorted(alln)),
                        'D-ALL-16x13':cut(allr,alln,16,13),
                        'D-ALL-19x9':cut(allr,alln,19,9)})
