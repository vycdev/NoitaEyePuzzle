"""Necessary inverse-name/S3 rank/Hall screen, no whole-window chart law."""
from m110_1228_sources import *
FULL=(1<<83)-1
defs(ROOT/'scripts/m108_1216_root.py',{'matching'},globals())
@lru_cache(None)
def qs(kind,b,t):
    d=next(x for x in designs() if x['kind']==kind)
    states={0}
    for u in range(t+1):
        if u in boundaries(d,b):states={0}
        if u==t:return tuple(sorted({context(d,b,u,s) for s in states}))
        states={advance(d,b,u,s,a) for s in states for a in range(27)}
@lru_cache(maxsize=100000)
def cellmap(index,kind,key,b,t):
    d=dict(atlas_index=index,kind=kind);aa=atlas(index,key,phase(d,b,t));out=[-1]*83;images=0
    for a in range(27):
        for q in qs(kind,b,t):out[aa[3*a+q]]=a;images|=1<<aa[3*a+q]
    return tuple(out),images
def keyroot(d,key,ct,source_ties=True):
    sig=fixed_sigma(d) if d['route']=='c' else None
    dom={g:(1<<sig.index(g) if sig is not None else FULL) for r in ct for g in r};maps={};history={}
    for b,row in enumerate(ct):
        for t,g in enumerate(row):
            mp,im=cellmap(d['atlas_index'],d['kind'],key,b,t);maps[b,t]=mp;old=dom[g];dom[g]&=im
            if dom[g]!=old:history[g]=[b,t]
            if not dom[g]:return dict(status='REJECTS',key=key,constraint='EMPTY_INVERSE_NAME',cell=[b,t],glyph=g,previous_hex=hex(old),occupied_hex=hex(im)),dom
    if source_ties:
        changed=True
        while changed:
            changed=False
            for j,cl in enumerate(s3()['classes']):
                common=(1<<27)-1
                for b,t in cl:
                    g=ct[b][t];mp=maps[b,t];poss=0;dd=dom[g]
                    while dd:
                        bit=dd&-dd;z=bit.bit_length()-1;dd-=bit
                        if mp[z]>=0:poss|=1<<mp[z]
                    common&=poss
                    if not common:return dict(status='REJECTS',key=key,constraint='S3_EMPTY_COMMON_RANK',tie_class=j,cells=cl,first_cell=[b,t],glyph=g),dom
                for b,t in cl:
                    g=ct[b][t];old=dom[g];mp=maps[b,t];new=0;dd=old
                    while dd:
                        bit=dd&-dd;z=bit.bit_length()-1;dd-=bit
                        if mp[z]>=0 and (common>>mp[z])&1:new|=bit
                    if new!=old:
                        dom[g]=new;changed=True
                        if not new:return dict(status='REJECTS',key=key,constraint='S3_SHARED_GLYPH_EMPTY',tie_class=j,cells=cl,cell=[b,t],glyph=g),dom
    names,bad=matching(dom)
    if names is None:return dict(status='REJECTS',key=key,constraint='HALL_NAME_FAILURE',unmatched=bad,domain_sizes={str(g):v.bit_count() for g,v in dom.items()}),dom
    return dict(status='SURVIVES',key=key,minimum_domain=min(v.bit_count() for v in dom.values()),inverse_names=names),dom
def root(d,ct,source_ties=True,all_keys=False):
    tick=time.monotonic();rows=[]
    for k in d['keys']:
        rr,_=keyroot(d,k,ct,source_ties);rows.append(rr)
        if rr['status']=='SURVIVES' and not all_keys:break
    ok=any(x['status']=='SURVIVES' for x in rows)
    return dict(status='SURVIVES' if ok else 'REJECTS',seconds=time.monotonic()-tick,keys_tested=len(rows),rows=rows,complete_necessary_exclusion=not ok)
def load_packets():
    out=[];meta=read(R/'PINS1228.json')
    for name,p in [('Eye',meta['Eye_metadata_only'])]+[(f'parent{i}',p) for i,p in enumerate(meta['parents_metadata_only'])]:
        pp=Path(p['path']);actual=pin(pp);assert all(actual[k]==p[k] for k in ('bytes','sha256'))
        x=read(pp);ct=x.get('ct',x.get('ciphertext'));assert list(map(len,ct))==L
        out.append((name,ct))
    return out
