"""Supplemental direct scalar/run and map-form checks, independent of scorer."""
import collections,itertools,json,math,statistics
import amended as A
S=A.S
def direct(q):
    S0=q['S'];H=q['H'];masks=[set(range(n)) for n in S.C.OPEN];covered=[x.copy() for x in masks]
    for h in H:
        covered[h['i']].update(range(h['start'],h['end']));covered[h['j']].update(range(h['other_start'],h['other_end']))
    def flat(mask):
        c=collections.Counter(v for i,s in enumerate(S0) for t,v in enumerate(s) if t not in mask[i]);n=sum(c.values())
        return (83*sum(v*v for v in c.values())-n*n)/n if n else None
    vals=[];den=0;lc=[0]*64
    for x,y in itertools.combinations(S0,2):
        differences=[i for i,(a,b) in enumerate(zip(x,y)) if a!=b]
        if not differences or differences[0]==0:continue
        d=differences[0];bits=[int(d+k<len(x) and d+k<len(y) and x[d+k]==y[d+k]) for k in range(1,65)]
        lc=[a+b for a,b in zip(lc,bits)];den+=sum(bits)
        vals.extend(sum(1 for _ in it) for key,it in itertools.groupby(bits) if key==1)
    return dict(b=flat(masks),bc=flat(covered),Lmax=max(vals,default=0),N4=sum(v>=4 for v in vals),N8=sum(v>=8 for v in vals),RF_numerator=sum(v for v in vals if v>=2),RF_denominator=den,RF=sum(v for v in vals if v>=2)/den if den else None,lag_counts=lc)
def main():
    S.clock('supplemental_audit_before');S.checkseal('AMENDED_MAIN_FREEZE.json')
    qs=S.readrows(S.G/'main_v2/packets.jsonl');ss=S.readrows(S.G/'main_v2/scores.jsonl');fields=0;forms=collections.defaultdict(collections.Counter)
    for q,r in zip(qs,ss):
        a=direct(q)
        for k,v in a.items():
            assert (v is None and r[k] is None) or (abs(v-r[k])<1e-10 if isinstance(v,(int,float)) else v==r[k]),(q['trial'],q['id'],k)
            fields+=1
        if q['id'] in ('SUM83','AFF83'):
            k=q['key'];inv={v:i for i,v in enumerate(k['D'])}
            for h in q['H']:
                arrows=[(inv[x],inv[y]) for x,y in h['arrows']];x,y=arrows[0];u,v=arrows[1]
                scale=(v-y)*pow(u-x,-1,83)%83;offset=(y-scale*x)%83
                affine=all((scale*a+offset)%83==b for a,b in arrows)
                translation=all((b-a)%83==(y-x)%83 for a,b in arrows)
                forms[q['id']]['passages']+=1;forms[q['id']]['affine']+=affine;forms[q['id']]['translation']+=translation
    S.dump(S.D/'SUPPLEMENTAL_AUDIT.json',dict(rows=len(qs),direct_field_checks=fields,all='PASS',method='integer histogram flatness and itertools.groupby run recount independent of card helper; paired prefix differences enumerated explicitly',detected_map_forms={k:dict(v) for k,v in forms.items()},interpretation='Genuine SUM shared-word state maps are translations and commute. Detected chance isomorphs need not have that map form, so they can contribute measured noncommutation. No target passage maps used.'))
    S.clock('supplemental_audit_checkpoint')
if __name__=='__main__':main()
