from base531 import *

def rescore(stem,b2=True):
    packet=read(f'generated/solver/{stem}.input.json');p=packet['params'];cat=read(f'generated/solver/{stem}.catalogue.json')
    source=Source(read('generated/language_model.json')) if b2 else None;rows=[]
    for row in cat['classes']:
        text=split(row['plaintext'],p['lengths']);a=Q(row['class_mass'])*probability(p,text)
        row.update(A_weight=str(a),A_log2=logq(a) if a else None)
        if b2:
            b=logq(Q(row['class_mass']))+source.score(p,text)
            row['B2_log2']=b if math.isfinite(b) else None
        rows.append(row)
    output=dict(tag=packet['tag'],classes=len(rows),positive_classes=sum(Q(r['A_weight'])>0 for r in rows),rows=rows,stats=cat['stats'],arms={})
    for arm in (('A','B2') if b2 else ('A',)):
        logs=[r[arm+'_log2'] if r[arm+'_log2'] is not None else -math.inf for r in rows];z=lse(logs)
        if arm=='A':best=max((Q(r['A_weight']) for r in rows),default=Q(0));i=next((i for i,r in enumerate(rows) if best>0 and Q(r['A_weight'])==best),None)
        else:best=max(logs,default=-math.inf);i=next((i for i,v in enumerate(logs) if math.isfinite(v) and v==best),None)
        post=[2**(v-z) if math.isfinite(v) else 0. for v in logs]
        for row,v in zip(rows,post):row[arm+'_posterior']=v
        output['arms'][arm]=dict(index=i,selected=None if i is None else rows[i]['plaintext'],max_posterior=max(post,default=0.))
    save(f'generated/solver/{stem}.output.json',output)
    return output
