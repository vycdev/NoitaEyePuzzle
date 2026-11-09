"""Scalar first-empty-domain trace on the four allowed synthetic parents."""
from jc1215_common import *
def main(name='M1_BEATTY17'):
    from jc1215_models import rankperm,chart
    cfg=next(d for d in read(ROOT/'results/m1red_1210_20261108/FREEZE_JOB1210.json')['runtime']['designs'] if d['name']==name)
    P=cfg['periods'][0];k=cfg['ranks'][0];u=cfg['multipliers'][0];e=cfg['powers'][0];c=cfg['shifts'][0];sites=[(u*pow(a+1,e,83)+c)%83 for a in range(27)]
    masks=[{rankperm(cfg['base_name'],j+P*k)[x] for x in sites} for j in range(P)]
    rows=[]
    for i,p in enumerate(read(JOB/f'calls/parent_{name}.json')['parents']):
        gg=collections.defaultdict(list)
        for b,row in enumerate(p['ct']):
            for t,g in enumerate(row):
                q=dict(body=b,cell=t,phase=(t if t<49 else t-ALIGN[b])%P,post=t>=49,bos=t==0)
                if not any(a['phase']==q['phase'] and a['post']==q['post'] and a['bos']==q['bos'] and (not q['post'] or a['body']==q['body']) for a in gg[g]):gg[g].append(q)
        groups=sorted(sorted(gg),key=lambda g:-len(gg[g]));dom=[set(range(83)) for _ in range(83)];death=None;intersections=0
        for g in groups:
            m=dom[g]
            for q in gg[g]:
                allow=set()
                if q['bos']:allow=masks[q['phase']]
                else:
                    for off in (cfg['body_offsets'][q['body']] if q['post'] else [0]):
                        for v in range(3):allow.update(masks[(q['phase']+off+v)%P])
                    if q['post']:allow={chart(q['body'])[x] for x in allow}
                before=len(m);m=m&allow;intersections+=1
                if not m:death=dict(glyph=g,requirement=q,before_size=before,allowed_size=len(allow),after_size=0,intersection_ordinal=intersections);break
            dom[g]=m
            if death:break
        rows.append(dict(parent=i,outer=dict(period=P,rank=k,multiplier=u,power=e,shift=c),first_empty=death,scope='First unaliased outer tuple, same stable group/requirement ordering; not a universal first-death cell'))
    dump('FIRST_CONSTRAINT1215_'+name,dict(utc=utc(),rows=rows,Eye_bytes_opened=0,method='Scalar set arithmetic, independent of copied C++ diagnostic'))
if __name__=='__main__':main(sys.argv[1] if len(sys.argv)>1 else 'M1_BEATTY17')
