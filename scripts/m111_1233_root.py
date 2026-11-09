"""Naming-invariant necessary root, with literal finite death certificates."""
from m111_1233_admission import *
def root0(ct,no_reset=False):
    _,forks=geometry();checks=[]
    for (a,b),f in sorted(forks.items()):
        for t in range(f):
            if ct[a][t]!=ct[b][t]:return dict(status='REJECTS',certificate=dict(reason='IDENTICAL_INITIAL_PLAINTEXT_PREFIX',cells=[[a,t],[b,t]],values=[ct[a][t],ct[b][t]],model_fact='Common reset, same source prefix, deterministic encoder.'))
        if ct[a][f]==ct[b][f]:return dict(status='REJECTS',certificate=dict(reason='FIRST_SOURCE_FORK_INJECTIVITY',cells=[[a,f],[b,f]],glyph=ct[a][f]))
    if not no_reset:
        for a,z in ((28,32),(36,49)):
            for t in range(a,z):
                if ct[0][t]!=ct[1][t]:return dict(status='REJECTS',certificate=dict(reason='REJOINED_MASK_SEGMENT',cells=[[0,t],[1,t]],values=[ct[0][t],ct[1][t]]))
    return dict(status='SURVIVES',necessary_only=True,full_model_SAT=False)
def pattern_certificate(a,b,coords):
    f={};g={}
    for t,(x,y)in enumerate(zip(a,b)):
        if x in f and f[x][0]!=y:return dict(reason='COPY_MAP_NOT_FUNCTIONAL',offsets=[f[x][1],t],source_glyph=x,target_glyphs=[f[x][0],y],coordinates=coords)
        if y in g and g[y][0]!=x:return dict(reason='COPY_MAP_NOT_INJECTIVE',offsets=[g[y][1],t],source_glyphs=[g[y][0],x],target_glyph=y,coordinates=coords)
        f[x]=(y,t);g[y]=(x,t)
    return None
def root1(ct,round2=False):
    base=root0(ct,no_reset=round2)
    if base['status']=='REJECTS':return base
    for j,(a,s,b,t,n)in enumerate(OLD_COPIES):
        cert=pattern_certificate(ct[a][s:s+n],ct[b][t:t+n],[[a,s],[b,t],n])
        if cert:return dict(status='REJECTS',certificate=dict(window='old'+str(j),**cert))
    for w in windows():
        if not round2 and not uninterrupted(w):continue
        cert=pattern_certificate(ct[w['i']][w['start']:w['end']],ct[w['j']][w['other_start']:w['other_end']],[[w['i'],w['start']],[w['j'],w['other_start']],w['length']])
        if cert:return dict(status='REJECTS',certificate=dict(window='S3'+str(w['clause']),**cert))
    return dict(status='SURVIVES',necessary_only=True,full_model_SAT=False,latent_action_word_equalities=True)
def empty_first_round():
    setup();clock('stage3_first_round');pushed('ADMISSION1233');ad=read(R/'ADMISSION1233.json');assert not ad['admitted']
    dump('ROOT_FREEZE1233',dict(utc=utc(),eligible=ad['admitted'],rule='Only admitted designs enter actual Eye+8parent calls. root0 checks109opening+17mask implications, root1 adds only uninterrupted latent-action-word copy implications; no surface-copy premise after49. Necessary root survival is not full decoder feasibility.',code=pin(Path(__file__)),positive_controls_each=100,faults='100 initial-prefix one-tie faults for root0;100 single copied-target glyph faults that break a witnessed within-window equality for root1. Must all reject before actual access.',Eye_parent_reads=0))
    checkpoint('stage3 freeze empty first-round root cohort')
    dump('EYE_CONTRAST1233',dict(utc=utc(),round=1,eligible=0,rows=[],labels=dict(EYE_SURVIVES=0,DIES_WITH_PARENTS=0,EYE_ONLY_DEATH=0,UNKNOWN=0),Eye_parent_reads=0,reason='All12 designs fail synthetic admission; no actual root call is authorized.'))
    checkpoint('stage3 first-round roots conditional cohort empty')
if __name__=='__main__':globals()[sys.argv[1]]()
